"""The Starling Tinker set's own look (curator 2026-11-20): Starling gold metal, darker leather, and the boots' fur
cuffs replaced by a gold trim. Homebrew Dwemer Armor's meshes stay untouched (its author, Bottlesda, asks to be
contacted before forks or asset use; modified files may be released with credit): everything is done with the
set's own texture sets, swapped onto its shapes by alternate textures, and one new mesh of our own.

  * Gold: every environment-mapped (metal) shape's texture set becomes polished Starling gold, the recipe of Sunrise,
    Clockwork Thunder and the Starling Power Armor (StingAndRise's gold_set: the metal's luminance onto GOLD_RAMP,
    the normal map's highlight mask raised, a Complex Material mask so Bottled Shaders reflects the live
    surroundings, Sunrise's gold chrome cubemap where Complex Material is off). Metal = the texture set's own env
    mask; a set without one (Dwemer metal sheet) is all metal. The glass lenses keep theirs.
  * Leather and cloth: the diffuse at LEATHER_DARK (the preview the curator chose had it so); normal maps kept.
  * Fur: the boots' fur cuff (`boots:1`, alpha-tested fur cards) gets a fully transparent diffuse, so it draws
    nothing; the ground model's too.
  * Boot trim: a gold band round the top of each boot shaft with a rolled lip over its edge, built on the shaft
    (`boots:0`) of each of the four worn boots (male / female, weights 0 / 1, same topology), skinned with the
    shaft's own bone weights, worn as a second armor addon. Plain gold texture set: Sunrise's ornament set.
  * Sources: the game's archives, or Pretty Enderal Armory (credit Caenraes) where it wins; never another loose
    retexture (tinker.LOOSE_OK).

Writes the textures and meshes into the MO2 mod `Zenderal - Prophecy Armor Sets` (not committed) and
tools/tinker.json, which 01-build-sets.py turns into the texture sets, the alternate textures and the trim's armor
addon. Usage:  python src/ProphecySets/tools/03-build-tinker.py   (then 01-build-sets.py)
"""
import json
import shutil
import math
import os
import sys
import tempfile
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tinker  # noqa: E402

sr = tinker.sr
sys.path.insert(0, tinker.TOOLS['pynifly'])
from pyn.pynifly import NifFile  # noqa: E402
from pyn.nifdefs import PynBufferTypes, BSTriShapeBuf, ShaderFlags1  # noqa: E402

OUT_MOD = os.path.join(tinker.MODS, 'Zenderal - Prophecy Armor Sets')
TEX = 'Zenderal\\ProphecySets\\StarlingTinker'          # under textures\ and meshes\
JSON = os.path.join(HERE, 'tinker.json')
LEATHER_DARK = 0.7
# curator 2026-11-20: "change the red colour hood / scarf and belt to a black": the Dragonborn Dark Elf hood
# (Dark_Elf_Outfit_male_hood_1, both helms), its robe as the scarf (Dark_Elf_Outfit_male_robe_1) and the Stormcloak
# Solitude cuirass as the waist sash (Anus2); each texture is used by that shape alone in the set
BLACK_CLOTH = ('Dark_Elf_Outfit_male_body02', 'Dark_Elf_Outfit_male_hood02', 'StormcloaksCuirasssolitudeF')
BLACK = (0.025, 0.11, (0.95, 0.97, 1.0))   # charcoal = base + gain * relative brightness, a touch cool
GOLD_E = 'Zenderal\\StingAndRise\\RiseGold_e.dds'        # Sunrise's gold chrome cubemap (Patch Collection)
ORNAMENT = ('Zenderal\\StingAndRise\\RiseOrnament_d.dds', 'Zenderal\\StingAndRise\\RiseOrnament_n.dds',
            'Zenderal\\StingAndRise\\RiseOrnament_m.dds')  # Sunrise's plain polished-gold set (Patch Collection)
FUR_SHAPE = 'boots:1'
SHAFT_SHAPE = 'boots:0'
BOOTS = {('male', 0): 'HBR\\HomeBrewBoots_0.nif', ('male', 1): 'HBR\\HomeBrewBoots_1.nif',
         ('female', 0): 'HBR\\F\\HomeBrewBoots_0.nif', ('female', 1): 'HBR\\F\\HomeBrewBoots_1.nif'}
TRIM = {('male', 0): 'BootTrim_0.nif', ('male', 1): 'BootTrim_1.nif',
        ('female', 0): 'F\\BootTrim_0.nif', ('female', 1): 'F\\BootTrim_1.nif'}
TRIM_N = 72                     # columns round each boot
# the trim's profile, top to bottom: ('rim', radial, axial) = offsets from the shaft's top edge (radial outward
# from the leg's axis, axial up it); ('band', down, radial) = a point `down` below the edge on the shaft, pushed out.
# The lip starts inside the shaft, rolls over its edge and comes down as a bead; the band covers the shaft's top
# 6.3 units (the shaft's own texture has fur painted there), with a second bead at its foot, tucked in at the end.
PROFILE = [('rim', -0.55, -0.9), ('rim', -0.25, 0.25), ('rim', 0.30, 0.55), ('rim', 0.95, 0.30), ('rim', 1.15, -0.30),
           ('band', 0.9, 0.85), ('band', 1.4, 0.62), ('band', 2.4, 0.58), ('band', 3.4, 0.58), ('band', 4.3, 0.62),
           ('band', 4.9, 0.95), ('band', 5.5, 0.95), ('band', 6.0, 0.55), ('band', 6.3, 0.05)]


def rel_tex(p):
    """A texture-set path without its 'textures\\' prefix, as a TXST holds it."""
    p = p.replace('/', '\\')
    return p[9:] if p.lower().startswith('textures\\') else p


def out_path(kind, rel):
    return os.path.join(OUT_MOD, kind, *rel.split('\\'))


# ---------------------------------------------------------------- textures
def resize_to(a, shape):
    from PIL import Image
    if a.shape[:2] == shape:
        return a
    return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize(shape[::-1], Image.BILINEAR),
                      np.float32) / 255


def metal_weight(mask_rel, shape):
    if not mask_rel:
        return np.ones(shape, np.float32)
    m = resize_to(tinker.texture(mask_rel)[..., 0], shape)
    return sr.smoothstep(sr.METAL_MASK[0], sr.METAL_MASK[1], m)


def gold_diffuse(diffuse_rel, mask_rel, name):
    d = tinker.texture(diffuse_rel)
    metal = metal_weight(mask_rel, d.shape[:2])
    on = metal > 0.5
    assert on.mean() > 0.02, (diffuse_rel, 'hardly any metal')
    lum = d[..., :3] @ np.array([0.299, 0.587, 0.114])
    lo, hi = np.percentile(lum[on], [5, 95])
    rgb = sr.ramp(np.clip((lum - lo) / (hi - lo), 0, 1), sr.GOLD_RAMP) * metal[..., None] \
        + d[..., :3] * LEATHER_DARK * (1 - metal[..., None])
    rel = f'{TEX}\\{name}_d.dds'
    sr.write_texture(np.concatenate([rgb, d[..., 3:4]], -1), out_path('textures', rel), 'BC7_UNORM')
    return rel, float(on.mean()), rgb[on].mean(0)


def gold_normal(normal_rel, mask_rel, name):
    n = tinker.texture(normal_rel)
    metal = metal_weight(mask_rel, n.shape[:2])
    a0 = n[..., 3]
    spec = np.clip(sr.SPEC[0] + sr.SPEC[1] * (a0 - sr.SPEC[2]), 0, 1)
    out = n.copy()
    out[..., 3] = spec * metal + a0 * (1 - metal)
    rel = f'{TEX}\\{name}_n.dds'
    sr.write_texture(out, out_path('textures', rel), 'BC7_UNORM')
    return rel


def gold_mask(mask_rel, shape, name):
    """The Complex Material mask (StingAndRise's gold_set), checked the way Bottled Shaders tests it."""
    metal = metal_weight(mask_rel, shape)
    on = metal > 0.5
    if mask_rel:
        m = resize_to(tinker.texture(mask_rel)[..., 0], shape)
        mlo, mhi = np.percentile(m[on], [5, 95])
        worn = 1.0 - np.clip((m - mlo) / max(mhi - mlo, 1e-3), 0, 1)
    else:
        worn = np.zeros(shape, np.float32)
    gloss = sr.COMPLEX[1] - sr.COMPLEX_GLOSS_VAR * worn
    cm = np.stack([sr.COMPLEX[0] * metal, gloss * metal + sr.LEATHER_GLOSS * (1 - metal), sr.COMPLEX[2] * metal,
                   np.zeros_like(metal)], -1)
    rel = f'{TEX}\\{name}_m.dds'
    path = out_path('textures', rel)
    sr.write_texture(cm, path, 'BC7_UNORM')
    back = sr.load_image(open(path, 'rb').read())
    mip = sr.smallest_mip(path)
    eps = 4.0 / 255.0
    assert back[..., 3].max() <= eps and mip[3] < 1 - eps, (rel, 'alpha lost: not complex')
    assert max(abs(mip[0] - mip[1]), abs(mip[0] - mip[2]), abs(mip[1] - mip[2])) >= 2 * eps, (rel, 'grey 1x1 mip', mip)
    return rel


def dark_diffuse(diffuse_rel, name):
    d = tinker.texture(diffuse_rel).copy()
    rgb = d[..., :3]
    if stem(diffuse_rel, '_d') in BLACK_CLOTH:
        # the red cloth to near-black charcoal: each red texel's brightness, relative to the red's own 95th
        # percentile, onto BLACK (keeps the folds); weight by redness, so stitching and straps only darken
        red = rgb[..., 0] - np.maximum(rgb[..., 1], rgb[..., 2])
        w = sr.smoothstep(0.015, 0.06, red)
        lum = rgb @ np.array([0.299, 0.587, 0.114])
        top = np.percentile(lum[w > 0.5], 95)
        assert (w > 0.5).mean() > 0.05, (diffuse_rel, 'hardly any red')   # the Stormcloak atlas: the sash is a corner
        rel_l = np.clip(lum / top, 0, 1.2)
        black = (BLACK[0] + BLACK[1] * rel_l)[..., None] * np.array(BLACK[2])
        d[..., :3] = black * w[..., None] + rgb * LEATHER_DARK * (1 - w[..., None])
        print('  black   %-58s %d%% red recoloured' % (diffuse_rel, 100 * (w > 0.5).mean()))
    else:
        d[..., :3] = rgb * LEATHER_DARK
    rel = f'{TEX}\\{name}_d.dds'
    sr.write_texture(d, out_path('textures', rel), 'BC7_UNORM')
    return rel


def base_name(p):
    return os.path.splitext(os.path.basename(p.replace('\\', '/')))[0]


def stem(p, suffix):
    """A texture's file name without its extension and its own _d / _n / _m suffix."""
    b = base_name(p)
    return b[:-len(suffix)] if b.lower().endswith(suffix) else b


# ---------------------------------------------------------------- the boot trim
def ray_hits(O, D, V, T):
    """Möller-Trumbore: for one ray, (t, triangle, barycentric u, v) of every hit, t > 0."""
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    e1, e2 = b - a, c - a
    p = np.cross(D, e2)
    det = (e1 * p).sum(1)
    ok = np.abs(det) > 1e-9
    inv = np.where(ok, 1.0 / np.where(ok, det, 1), 0)
    s = O - a
    u = (s * p).sum(1) * inv
    q = np.cross(s, e1)
    v = (q * D).sum(1) * inv
    t = (q * e2).sum(1) * inv
    m = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 0)
    return [(t[i], i, u[i], v[i]) for i in np.where(m)[0]]


def build_trim_geometry(V, T, W):
    """The trim's (P, T, UV, weights) on a boot shaft (V, T, per-vertex {bone: weight} W), both legs."""
    E = Counter(tuple(sorted(e)) for t in T for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])))
    P_all, T_all, UV_all, W_all = [], [], [], []
    for side in (1, -1):
        leg = np.sign(V[:, 0]) == side
        tri = T[leg[T].all(1)]
        rim_edges = [e for e, c in E.items() if c == 1 and leg[list(e)].all() and V[list(e), 2].min() > 20]
        rim_v = sorted({i for e in rim_edges for i in e})
        assert len(rim_v) >= 8, ('no rim', side, len(rim_v))
        low = leg & (V[:, 2] > 13) & (V[:, 2] < 18)
        c_top, c_low = V[rim_v].mean(0), V[low].mean(0)
        ax = (c_top - c_low) / np.linalg.norm(c_top - c_low)
        e1 = np.array([1.0, 0, 0]) - ax * ax[0]
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(ax, e1)
        # the rim as a closed loop by angle round the axis
        def ang(p):
            r = p - c_low
            return math.atan2(r @ e2, r @ e1)
        loop = sorted(rim_v, key=lambda i: ang(V[i]))
        angles = np.array([ang(V[i]) for i in loop])
        rows = []
        for j in range(TRIM_N):
            th = -math.pi + 2 * math.pi * j / TRIM_N
            d = math.cos(th) * e1 + math.sin(th) * e2
            # the rim point at this angle: between the two loop vertices round it
            k = np.searchsorted(angles, th) % len(loop)
            i0, i1 = loop[k - 1], loop[k]
            a0, a1 = angles[k - 1], angles[k]
            span = (a1 - a0) % (2 * math.pi)
            f = ((th - a0) % (2 * math.pi)) / span if span > 1e-9 else 0.0
            R = V[i0] * (1 - f) + V[i1] * f
            wR = {b: W[i0].get(b, 0) * (1 - f) + W[i1].get(b, 0) * f for b in set(W[i0]) | set(W[i1])}
            h_rim = (R - c_low) @ ax
            col = []
            for kind, x, y in PROFILE:
                if kind == 'rim':
                    col.append((R + x * d + y * ax, wR))
                    continue
                h = h_rim - x
                O = c_low + h * ax
                hits = ray_hits(O, d, V, tri)
                assert hits, ('no shaft under the trim', side, j, x)
                t, ti, u, v = max(hits)
                S = O + t * d
                vi = tri[ti]
                bw = (1 - u - v, u, v)
                w = {}
                for n, b in zip(vi, bw):
                    for bone, ww in W[n].items():
                        w[bone] = w.get(bone, 0) + ww * b
                col.append((S + y * d, w))
            rows.append(col)
        base = sum(len(p) for p in P_all)
        P = np.array([[p for p, _ in col] for col in rows])          # (N, rows, 3)
        nr = P.shape[1]
        idx = lambda j, r: base + j * nr + r                          # noqa: E731
        Tt = []
        for j in range(TRIM_N):
            jn = (j + 1) % TRIM_N
            for r in range(nr - 1):
                Tt += [(idx(j, r), idx(jn, r), idx(jn, r + 1)), (idx(j, r), idx(jn, r + 1), idx(j, r + 1))]
        P_all.append(P.reshape(-1, 3))
        T_all.append(np.array(Tt))
        UV_all.append(np.array([[4.0 * j / TRIM_N, r / (nr - 1)] for j in range(TRIM_N) for r in range(nr)]))
        W_all += [w for col in rows for _, w in col]
    P, Tr, UV = np.vstack(P_all), np.vstack(T_all), np.vstack(UV_all)
    # outward normals: flip the winding if the band's faces point at the legs' axes
    N = sr.vertex_normals(P, Tr)
    out = np.sign(P[:, 0])[:, None] * 0
    centre = np.array([np.sign(p[0]) for p in P])
    radial = P.copy()
    for s in (1, -1):
        m = centre == s
        radial[m] -= P[m].mean(0)
    radial[:, 2] = 0
    if (N * radial).sum(1).mean() < 0:
        Tr = Tr[:, ::-1]
        N = sr.vertex_normals(P, Tr)
    assert (N * radial).sum(1).mean() > 0, 'trim normals point inward'
    del out
    return P, Tr, UV, N, W_all


def write_trim(src_path, out_rel):
    nif = NifFile(src_path)
    s = next(x for x in nif.shapes if x.name == SHAFT_SHAPE)
    V = np.array(s.verts, float)
    T = np.array(s.tris, int)
    W = [dict() for _ in V]
    for b, lst in s.bone_weights.items():
        for vi, w in lst:
            W[vi][b] = w
    P, Tr, UV, N, Wt = build_trim_geometry(V, T, W)
    tmp = os.path.join(tempfile.mkdtemp(), 'trim.nif')
    dst = NifFile()
    dst.initialize('SKYRIMSE', tmp, 'NiNode', 'BootTrim')
    props = BSTriShapeBuf()
    props.bufType = PynBufferTypes.BSTriShapeBufType
    o = dst.createShapeFromData('StarlingTinkerBootTrim', [tuple(p) for p in P], [tuple(t) for t in Tr],
                                [tuple(u) for u in UV], [tuple(n) for n in N], props=props)
    s.shader.properties.copyto(o.shader.properties)
    p = o.shader.properties
    p.bufType = PynBufferTypes.BSLightingShaderPropertyBufType
    p.Shader_Type = 1                                                       # environment map
    p.Shader_Flags_1 = p.Shader_Flags_1 | ShaderFlags1.ENVIRONMENT_MAPPING | ShaderFlags1.SKINNED
    p.Env_Map_Scale = 1.0
    p.Glossiness = 80.0
    p.Spec_Str = 1.0
    o.save_shader_attributes()
    for slot, path in (('Diffuse', ORNAMENT[0]), ('Normal', ORNAMENT[1]), ('EnvMap', GOLD_E), ('EnvMask', ORNAMENT[2])):
        o.set_texture(slot, 'textures\\' + path)
    o.skin()
    o.set_global_to_skin(s.global_to_skin)
    bones = sorted({b for w in Wt for b, x in w.items() if x > 1e-4})
    for b in bones:
        o.add_bone(b, nif.nodes[b].transform)
    for b in bones:
        o.set_skin_to_bone_xform(b, s.get_shape_skin_to_bone(b))
    per_bone = {b: [] for b in bones}
    for vi, w in enumerate(Wt):
        top = sorted(((x, b) for b, x in w.items() if x > 1e-4), reverse=True)[:4]
        tot = sum(x for x, _ in top)
        for x, b in top:
            per_bone[b].append((vi, x / tot))
    for b in bones:
        o.setShapeWeights(b, per_bone[b])
    o.set_partitions(s.partitions, [0] * len(Tr))
    dst.save()
    path = out_path('meshes', f'{TEX}\\{out_rel}')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    shutil.move(tmp, path)
    back = NifFile(path).shapes[0]
    assert len(back.verts) == len(P) and len(back.tris) == len(Tr), 'trim read-back'
    return f'{TEX}\\{out_rel}', len(P), len(Tr), bones


# ---------------------------------------------------------------- main
def main():
    for kind in ('textures', 'meshes'):          # regenerated whole: nothing renamed lingers
        shutil.rmtree(out_path(kind, TEX), ignore_errors=True)
    models = {}
    for root, _, files in os.walk(tinker.HBR):
        for f in files:
            if f.lower().endswith('.nif') and 'dagger' not in f.lower():
                rel = os.path.relpath(os.path.join(root, f), tinker.HBR).replace('/', '\\')
                models[rel.lower()] = tinker.geometry(os.path.join(root, f))
    txst, entries = {}, {}
    names, files = set(), set()

    def unique(n):
        k, i = n, 2
        while k in names:
            k, i = f'{n}{i}', i + 1
        names.add(k)
        return k

    def fname(n, suffix):
        """A file stem for <stem><suffix>.dds, unique among the generated files."""
        k, i = n, 2
        while (k + suffix).lower() in files:
            k, i = f'{n}{i}', i + 1
        files.add((k + suffix).lower())
        return k

    built = {}
    for model, shapes in sorted(models.items()):
        for sh in shapes:
            tex = sh['textures']
            dif = tex.get('diffuse', '')
            low = dif.lower()
            if not dif or 'actors\\character' in low or '\\glass\\' in low:
                continue                                                   # skin, glass: as they are
            if sh['name'] == FUR_SHAPE:
                key = ('fur',)
            elif sh['env']:
                key = ('gold', low, tex.get('normal', '').lower(), tex.get('envmask', '').lower())
            else:
                key = ('leather', low, tex.get('normal', '').lower())
            if key not in txst:
                name = unique(stem(dif, '_d') if key[0] != 'fur' else 'FurHidden')
                if key[0] == 'fur':
                    rel = f'{TEX}\\Transparent_d.dds'
                    sr.write_texture(np.zeros((4, 4, 4), np.float32), out_path('textures', rel), 'BC7_UNORM')
                    txst[key] = dict(edid=f'ZPS_StarlingTinker_Tex{name}', diffuse=rel, normal=rel_tex(tex['normal']))
                elif key[0] == 'gold':
                    d_rel, share, mean = gold_diffuse(dif, tex.get('envmask'), fname(stem(dif, '_d'), '_d'))
                    nk = ('n', key[2], key[3])
                    if nk not in built:
                        built[nk] = gold_normal(tex['normal'], tex.get('envmask'), fname(stem(tex['normal'], '_n'), '_n'))
                    shape = tinker.texture(dif).shape[:2]
                    mk = ('m', key[3], shape)
                    if mk not in built:
                        mstem = stem(tex['envmask'], '_m') if tex.get('envmask') else stem(dif, '_d')
                        built[mk] = gold_mask(tex.get('envmask'), shape, fname(mstem, '_m'))
                    txst[key] = dict(edid=f'ZPS_StarlingTinker_Tex{name}', diffuse=d_rel, normal=built[nk],
                                     envmask=built[mk], env=GOLD_E)
                    print('  gold    %-58s %3d%% metal, gold mean %s' % (dif, 100 * share, ' '.join('%.2f' % v for v in mean)))
                else:
                    txst[key] = dict(edid=f'ZPS_StarlingTinker_Tex{name}', diffuse=dark_diffuse(dif, fname(stem(dif, '_d'), '_d')),
                                     normal=rel_tex(tex['normal']))
                    print('  leather %s' % dif)
            entries.setdefault(model, []).append(dict(name=sh['name'], index=sh['index'], txst=txst[key]['edid']))
    # the weight-0 and weight-1 meshes must swap the same shapes at the same indices (the record names only _1)
    for model in list(entries):
        if model.endswith('_0.nif'):
            twin = model[:-6] + '_1.nif'
            assert entries[model] == entries.get(twin), (model, 'differs from', twin)
    trims = {}
    for (sex, w), boots in BOOTS.items():
        rel, nv, nt, bones = write_trim(os.path.join(tinker.HBR, boots), TRIM[(sex, w)])
        trims[f'{sex}{w}'] = rel
        print('  trim    %-30s %d vertices, %d triangles, bones %s' % (rel, nv, nt, ', '.join(bones)))
    out = dict(txst=list(txst.values()), models={m: e for m, e in entries.items() if not m.endswith('_0.nif')},
               trim=dict(male=trims['male1'], female=trims['female1'], armo='ZPS_StarlingTinker_Boots',
                         copy_arma='ZPS_StarlingTinker_0HBRDweBootsAA'))
    json.dump(out, open(JSON, 'w', encoding='utf-8'), indent=1)
    print('%d texture sets, %d models swapped -> %s' % (len(out['txst']), len(out['models']), JSON))


if __name__ == '__main__':
    main()
