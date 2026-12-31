"""Bakes Forbidden Witchcraft's pit arm (fosa01.nif, MVL_Costra00: one BSTriShape skinned to MVL_X00..X25) into RIGID pieces, one per
group of bones that ZenProphecyRage.dll moves as a unit (X00 the arm below the wrist, X10 the wrist, X11/14/17/20/23 the finger chains).

Why: the orb is a WORN armor nif. The engine pulls every skinned shape of a worn nif out to the actor's skeleton and binds its bones by
NAME; our ZP_OrbHand{i}_X## bones are not skeleton bones, so the skinned arms never drew (curator 2026-12-31: "clouds were not hiding the
arms"). Rigid pieces parented to the bone nodes stay in the nif's own tree, follow the holder, and still curl when the DLL rotates the
wrist and finger-root nodes.

Measured 17:10 with PyNifly: bone_world(b) @ skin_to_bone(b) @ v == v to 1e-3 for every vertex, so a piece in its group bone's space is
exactly skin_to_bone(group) @ v. Output: a PyNifly-written nif (root MVL_Fosa > X00 > ... bone chain with FW's local transforms, pieces
named Piece_X## under their group bone, FW's Glow Map shader + alpha per piece) that 20-build-occult-orb.py splices into the hand nif."""
import os
import sys
import numpy as np

GROUPS = (0, 10, 11, 14, 17, 20, 23)       # the bones the DLL moves (every other bone rides its nearest ancestor among these)


def bake(pynifly_dir, pit_nif_path, out_path, emissive=(0.55, 0.22, 0.95, 1.0), emissive_mult=1.2):
    sys.path.insert(0, pynifly_dir)
    from pyn.pynifly import NifFile, nifly
    from pyn.nifdefs import BSTriShapeBuf, PynBufferTypes
    from pyn.structs import TransformBuf
    M4 = lambda tb: np.array(tb.to_matrix()._array, dtype=float)
    src = NifFile(pit_nif_path)
    s = next(x for x in src.shapes if x.name == 'MVL_Costra00')
    assert s.has_skin_instance and np.allclose(M4(s.transform), np.eye(4)), 'the arm moved'
    nodes = src.nodes
    names = ['MVL_X%02d' % i for i in range(26)]
    assert all(n in nodes for n in names), 'bones'
    parent = {n: nodes[n].parent.name for n in names}
    assert parent['MVL_X00'] == 'MVL_Cuerpo' and all(parent[n] in names for n in names[1:]), parent

    def world(name):
        M = np.eye(4); n = nodes[name]
        while n.name != 'MVL_Cuerpo':
            M = M4(n.transform) @ M; n = n.parent
        return M

    def group_of(i):
        n = names[i]
        while int(n[5:]) not in GROUPS:
            n = parent[n]
        return int(n[5:])
    groups = [group_of(i) for i in range(26)]
    v = np.array(s.verts, dtype=float); nrm = np.array(s.normals, dtype=float); uv = [tuple(u) for u in s.uvs]; tris = np.array(s.tris)
    bw = s.bone_weights
    dom = np.full(len(v), -1); best = np.zeros(len(v))
    for i, b in enumerate(names):
        for vi, w in bw[b]:
            if w > best[vi]:
                best[vi] = w; dom[vi] = i
    assert (dom >= 0).all(), 'unweighted vertex'
    vgroup = np.array([groups[d] for d in dom])
    # reconstruction check (the whole point: bone_world @ skin_to_bone is the identity on the bind pose)
    for i, b in enumerate(names):
        stb = M4(s.get_shape_skin_to_bone(b)); W = world(b); idx = np.where(dom == i)[0]
        if len(idx):
            hv = np.c_[v[idx], np.ones(len(idx))]; back = (W @ stb @ hv.T).T[:, :3]
            assert np.abs(back - v[idx]).max() < 1e-2, (b, np.abs(back - v[idx]).max())

    dst = NifFile()
    dst.initialize('SKYRIMSE', out_path, 'BSFadeNode', 'MVL_Fosa')
    made = {}
    for n in names:                                    # parents come first in X00..X25 order (asserted)
        p = parent[n]; assert p == 'MVL_Cuerpo' or p in made, (n, p)
        x = TransformBuf(); nodes[n].transform.copyto(x)
        made[n] = dst.add_node(n, x, None if p == 'MVL_Cuerpo' else made[p])
    textures = [s.shader._readtexture(src._handle, s._handle, i + 1) for i in range(9)]
    pieces = 0
    for g in GROUPS:
        gname = 'MVL_X%02d' % g; stb = M4(s.get_shape_skin_to_bone(gname)); R = stb[:3, :3]
        idx = np.where(vgroup == g)[0]
        remap = -np.ones(len(v), dtype=int); remap[idx] = np.arange(len(idx))
        tsel = tris[(vgroup[tris] == g).all(axis=1)]       # triangles wholly in the group (a seam triangle goes to the group of its first vertex)
        seam = tris[(vgroup[tris] != g).any(axis=1) & (vgroup[tris[:, 0]] == g)]
        extra = sorted(set(seam.ravel()) - set(idx))
        if extra:
            idx = np.r_[idx, extra]; remap[extra] = np.arange(len(idx) - len(extra), len(idx)); tsel = np.r_[tsel, seam]
        hv = np.c_[v[idx], np.ones(len(idx))]; lv = (stb @ hv.T).T[:, :3]
        ln = (R @ nrm[idx].T).T; ln /= np.linalg.norm(ln, axis=1, keepdims=True)
        props = BSTriShapeBuf(); props.bufType = PynBufferTypes.BSTriShapeBufType
        d = dst.createShapeFromData('Piece_X%02d' % g, [tuple(p) for p in lv], [tuple(int(a) for a in remap[t]) for t in tsel], [uv[i] for i in idx],
                                    [tuple(p) for p in ln], props=props, parent=made[gname])
        s.shader.properties.copyto(d.shader.properties)
        d.shader.properties.bufType = PynBufferTypes.BSLightingShaderPropertyBufType
        # FW's arm shader is 0x82400003 = Specular | SKINNED | Own_Emit | Remappable_Textures | ZBuffer_Test: the Skinned bit makes the
        # renderer bind the skinning technique, which these rigid pieces cannot feed (17:40: the first rigid build drew nothing either)
        assert d.shader.properties.Shader_Flags_1 & 0x2, hex(d.shader.properties.Shader_Flags_1)
        d.shader.properties.Shader_Flags_1 &= ~0x2
        # FWFosa.dds is near black (mean 24/255) and its glow map dim (18/255): a 3-unit black arm against the black clouds would draw and
        # still not be seen (18:20). Default shader with Own_Emit (already set) = a flat violet emission over the whole arm; the glow map
        # slot stays in the texture set unused.
        d.shader.properties.Shader_Type = 0
        d.shader.properties.Shader_Flags_2 &= ~0x40                    # Glow_Map off
        for ci, ev in enumerate(emissive):
            d.shader.properties.Emissive_Color[ci] = ev
        d.shader.properties.Emissive_Mult = emissive_mult
        d.shader.name = s.shader.name
        d.save_shader_attributes()
        for i, t in enumerate(textures):
            nifly.setShaderTextureSlot(dst._handle, d._handle, i, t.encode('utf-8'))
        d.has_alpha_property = True
        d.alpha_property.properties.flags = s.alpha_property.properties.flags
        d.alpha_property.properties.threshold = s.alpha_property.properties.threshold
        d.save_alpha_property()
        pieces += 1
    dst.save()
    # verify: re-read, every piece back in arm space must land on the source vertices
    chk = NifFile(out_path); cn = chk.nodes; worst = 0.0; nv = 0
    for sh in chk.shapes:
        g = sh.parent.name; M = np.eye(4); n = cn[g]
        while n.name != 'MVL_Fosa':
            M = M4(n.transform) @ M; n = n.parent
        pv = np.array(sh.verts); back = (M @ np.c_[pv, np.ones(len(pv))].T).T[:, :3]
        # each baked vertex must coincide with SOME source vertex (nearest)
        dmin = np.sqrt(((back[:, None, :] - v[None, :, :]) ** 2).sum(-1)).min(1)
        worst = max(worst, float(dmin.max())); nv += len(pv)
        assert sh.shader.properties.Shader_Type == 0 and sh.has_alpha_property and not (sh.shader.properties.Shader_Flags_1 & 0x2) and abs(sh.shader.properties.Emissive_Mult - emissive_mult) < 1e-4, sh.name
    assert worst < 0.05, worst
    assert len(chk.shapes) == len(GROUPS), len(chk.shapes)
    print(f'  arm baked: {pieces} rigid pieces, {nv} vertices (source {len(v)}), worst round-trip {worst:.4f}, groups {dict(zip(GROUPS, [int((vgroup == g).sum()) for g in GROUPS]))}')
    return out_path
