r"""Approximate stills of the Rage effect meshes, for the curator to judge a re-skin before it is deployed.

A numpy rasteriser, not the game: every attached sheet (BSTriShape) is drawn with its texture through its palette
at full alpha, every particle system as a spread of camera-facing sprites at random ages along its emitter's
directions (size from the emitter radius and the scale modifier, alpha from the simple colour modifier), every strip
system as ribbons along the same paths. Blending follows each shape's alpha property (additive or normal), colour
the effect shader's base colour x vertex colour x (palette lookup of the source texture's grey, row 1 - alpha).
Controllers, flipbooks, lag bones and skinning are ignored; the picture is the effect at its brightest moment, all
at once. Enough to compare a re-skin's look with the current one; it says nothing about timing.

Usage: python 04-preview-rage.py --out preview.png [--modlist E:\Zenderal] [--size 480]
Renders two rows per mesh: the current (tools/01, from the live Patch Collection copy) and tools/03's blood build.
"""
import argparse
import importlib.util
import os
import struct
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'src', 'Prophecy', 'tools'))
sys.path.insert(0, os.path.join(REPO, 'src', 'StingAndRise', 'tools'))
import _bsa                                                      # noqa: E402
import nifse                                                     # noqa: E402

_spec = importlib.util.spec_from_file_location('rb', os.path.join(HERE, '03-build-rage-blood.py'))
rb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rb)
rr = rb.rr
BS = chr(92)
NODE_TYPES = rr.NODE_TYPES
DRAWN = ('NiParticleSystem', 'BSTriShape', 'BSStripParticleSystem')
GAME_BSAS = ['E - Textures2.bsa', 'E - Textures1.bsa'] + [f'Skyrim - Textures{i}.bsa' for i in range(8, -1, -1)]
LABELS = {'DarkWarriorBeamSlash2Proj.nif': 'Shadowbringer (standing power attack)',
          'DarkWarriorBeamSlashProj.nif': 'Shadow Carve (forward power attack)',
          'DarkWarriorBeamSlashProj_Upgraded.nif': 'Heavenfall (sprinting power attack)',
          'DarkWarriorFlashProj.nif': 'Soulrender (side power attack, cuts)',
          'DarkWarriorPierceHazard.nif': 'Dark Deluge hazard (back power attack, ground)',
          'DarkWarriorPierceHazardCastProj.nif': 'Dark Deluge beam (back power attack)',
          'DarkWarriorSlashProj.nif': 'Bloodletter (side power attack, slash)',
          'MAGINV2.nif': 'Spike skewer (upgraded)', 'Maginv.nif': 'Spike skewer'}


# ---- textures ----------------------------------------------------------------------------------------------

class Textures:
    def __init__(self, modlist, profile, cache):
        self.modlist, self.cache = modlist, cache
        os.makedirs(cache, exist_ok=True)
        self.enabled = [l[1:].strip() for l in open(os.path.join(modlist, 'profiles', profile, 'modlist.txt'),
                                                    encoding='utf-8-sig') if l.startswith('+')]
        self.archives = None
        self.images = {}
        tools = __import__('json').load(open(os.path.join(REPO, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))
        self.texconv = os.path.join(os.path.dirname(tools['xedit']), 'Edit Scripts', 'Texconvx64.exe')

    def raw(self, path):
        path = path.lower()
        for m in self.enabled:
            f = os.path.join(self.modlist, 'mods', m, path)
            if os.path.isfile(f):
                return open(f, 'rb').read()
        if self.archives is None:
            self.archives = []
            for b in GAME_BSAS:
                p = os.path.join(self.modlist, 'Stock Game', 'Data', b)
                if os.path.isfile(p):
                    self.archives.append(_bsa.listing(p))
        for d, l in self.archives:
            if path in l:
                return _bsa.read(d, l[path])
        return None

    def get(self, path):
        """RGBA float array (H, W, 4) in 0..1, or None."""
        key = path.lower()
        if key in self.images:
            return self.images[key]
        png = os.path.join(self.cache, key.replace(BS, '_').replace('/', '_')[:-4] + '.png')
        if not os.path.isfile(png):
            data = self.raw(key)
            if data is None:
                self.images[key] = None
                return None
            with tempfile.TemporaryDirectory() as tmp:
                dds = os.path.join(tmp, 'tex.dds')
                open(dds, 'wb').write(data)
                r = subprocess.run([self.texconv, '-nologo', '-y', '-ft', 'png', '-f', 'R8G8B8A8_UNORM', '-m', '1',
                                    '-o', os.path.normpath(tmp), os.path.normpath(dds)], capture_output=True, text=True)
                outs = [f for f in os.listdir(tmp) if f.lower().endswith('.png')]
                assert r.returncode == 0 and outs, f'texconv failed on {path}: {r.stdout}{r.stderr}'
                os.replace(os.path.join(tmp, outs[0]), png)
        im = np.asarray(Image.open(png).convert('RGBA'), np.float32) / 255.0
        self.images[key] = im
        return im


def sample(im, uv):
    """Nearest, wrapping sample of an (H, W, 4) image at uv (N, 2)."""
    h, w = im.shape[:2]
    u = np.mod(uv[:, 0], 1.0)
    v = np.mod(uv[:, 1], 1.0)
    return im[np.clip((v * h).astype(int), 0, h - 1), np.clip((u * w).astype(int), 0, w - 1)]


# ---- scene -------------------------------------------------------------------------------------------------

def world_transforms(n):
    """block -> (t, R, s) world, walking the node tree from the roots; also which shapes sit under a billboard."""
    out, billboard = {}, set()

    def walk(k, t, R, s, bb):
        b = n.blocks[k]
        lt, lR, ls = nifse.transform(b)
        wt = t + s * (R @ lt)
        wR = R @ lR
        ws = s * ls
        out[k] = (wt, wR, ws)
        typ = n.btype(k)
        if typ == 'NiBillboardNode':
            bb = True
        if typ in NODE_TYPES:
            for c in nifse.node_children(b)[1]:
                if c >= 0:
                    walk(c, wt, wR, ws, bb)
        elif bb:
            billboard.add(k)
    for r in n.roots:
        walk(r, np.zeros(3), np.eye(3), 1.0, False)
    return out, billboard


def shape_vertices(b):
    """Positions, UVs and colours of a BSTriShape, skinned or not (bind pose)."""
    f = nifse.av_fields(b)
    o = f['end']
    desc = struct.unpack_from('<Q', b, o + 28)[0]
    ntri, nvert, dsize = struct.unpack_from('<HHI', b, o + 36)
    flags, off, vs = nifse._layout(desc)
    if dsize != nvert * vs + ntri * 6:
        return None
    p = o + 44
    buf = np.frombuffer(bytes(b[p:p + nvert * vs]), np.uint8).reshape(nvert, vs)
    pos = buf[:, 0:12].copy().view('<f4').reshape(nvert, 3).astype(np.float64)
    uv = buf[:, off(2):off(2) + 4].copy().view('<f2').reshape(nvert, 2).astype(np.float64) if flags & nifse.VF_UV else np.zeros((nvert, 2))
    col = buf[:, off(6):off(6) + 4].astype(np.float64) / 255.0 if flags & nifse.VF_COLORS else np.ones((nvert, 4))
    tris = np.frombuffer(bytes(b[p + nvert * vs:p + nvert * vs + ntri * 6]), '<u2').reshape(ntri, 3).astype(int)
    return pos, uv, col, tris


def shader_info(n, sh, al):
    s = n.blocks[sh]
    f = rb.effect_shader(s)
    f1, f2 = struct.unpack_from('<2I', s, f['flags1'])
    uvoff = struct.unpack_from('<2f', s, f['flags1'] + 8)
    uvscale = struct.unpack_from('<2f', s, f['flags1'] + 16)
    base = np.array(struct.unpack_from('<4f', s, f['base']))
    scale = struct.unpack_from('<f', s, f['base'] + 16)[0]
    additive = False
    if al >= 0 and n.btype(al) == 'NiAlphaProperty':
        a = n.blocks[al]
        flags = struct.unpack_from('<H', a, nifse.net_end(a))[0]
        additive = ((flags >> 5) & 0xF) == 1                     # destination ONE
    return dict(src=f['src'].decode('latin1'), grey=f['grey'].decode('latin1'), f1=f1, f2=f2, base=base,
                additive=additive, scale=scale, uvoff=np.array(uvoff), uvscale=np.array(uvscale),
                pal_color=bool(f1 & rb.F1_PAL_COLOR), pal_alpha=bool(f1 & rb.F1_PAL_ALPHA),
                vertex_alpha=bool(f1 & rb.F1_VERTEX_ALPHA), vertex_colors=bool(f2 & rb.F2_VERTEX_COLORS))


def emitter(n, k):
    """The particle system's emitter: dict(kind, obj, speed, decl, declvar, planar, planarvar, radius, life, dims)."""
    pf = nifse.particle_system_fields(n.blocks[k])
    em = None
    scales, color_mod, grav = [1.0], None, None
    for m in pf['mods']:
        if m < 0:
            continue
        t, b = n.btype(m), n.blocks[m]
        if t.startswith('NiPSys') and t.endswith('Emitter'):
            v = struct.unpack_from('<6f4f4f', b, nifse.MOD_BASE)
            em = dict(kind=t, speed=v[0], speedvar=v[1], decl=v[2], declvar=v[3], planar=v[4], planarvar=v[5],
                      color=v[6:10], radius=v[10], radiusvar=v[11], life=v[12], lifevar=v[13], obj=-1, dims=(0, 0, 0), meshes=[])
            p = nifse.MOD_BASE + 56
            if t == 'NiPSysMeshEmitter':
                nm = struct.unpack_from('<I', b, p)[0]
                em['meshes'] = [x for x in struct.unpack_from('<%di' % nm, b, p + 4) if x >= 0]
            else:
                em['obj'] = struct.unpack_from('<i', b, p)[0]
                if t == 'NiPSysBoxEmitter':
                    em['dims'] = struct.unpack_from('<3f', b, p + 4)
                elif t == 'NiPSysCylinderEmitter':
                    r_, h_ = struct.unpack_from('<2f', b, p + 4)
                    em['dims'] = (r_, r_, h_)
                elif t == 'NiPSysSphereEmitter':
                    r_ = struct.unpack_from('<f', b, p + 4)[0]
                    em['dims'] = (r_, r_, r_)
        elif t == 'BSPSysScaleModifier':
            scales = nifse.scale_values(b)
        elif t == 'BSPSysSimpleColorModifier':
            v = struct.unpack_from('<6f12f', b, nifse.MOD_BASE)
            color_mod = dict(fade_in=v[0], fade_out=v[1], c=[np.array(v[6 + 4 * i:10 + 4 * i]) for i in range(3)])
        elif t == 'NiPSysGravityModifier':
            axis = np.array(struct.unpack_from('<3f', b, nifse.MOD_BASE + 4))
            strength = struct.unpack_from('<f', b, nifse.MOD_BASE + 20)[0]
            grav = (axis, strength)
    return em, scales, color_mod, grav


def particles(n, k, xf, rng, count):
    """Sprites of particle system k: (N, 3) world centres, (N,) sizes, (N, 4) colours."""
    em, scales, cmod, grav = emitter(n, k)
    if em is None:
        return None
    t, R, s = xf.get(k, (np.zeros(3), np.eye(3), 1.0))
    if em['obj'] >= 0 and em['obj'] in xf:
        t, R, s = xf[em['obj']]
    dims = np.array(em['dims'])
    N = count
    if em['meshes']:
        pts = []
        for m in em['meshes']:
            if m in xf and n.btype(m) == 'BSTriShape':
                v = shape_vertices(n.blocks[m])
                if v is not None:
                    mt, mR, ms = xf[m]
                    pts.append((v[0] * ms) @ mR.T + mt)
        pts = np.concatenate(pts) if pts else t[None]
        origin = pts[rng.integers(0, len(pts), N)]
    else:
        if em['kind'] == 'NiPSysBoxEmitter':
            local = (rng.random((N, 3)) - 0.5) * dims
        elif em['kind'] == 'NiPSysCylinderEmitter':
            a = rng.random(N) * 2 * np.pi
            r_ = np.sqrt(rng.random(N)) * dims[0]
            local = np.stack([r_ * np.cos(a), r_ * np.sin(a), (rng.random(N) - 0.5) * dims[2]], 1)
        else:
            d = rng.normal(size=(N, 3))
            d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
            local = d * (rng.random(N) ** (1 / 3))[:, None] * dims[0]
        origin = (local * s) @ R.T + t
    decl = em['decl'] + (rng.random(N) * 2 - 1) * em['declvar']
    planar = em['planar'] + (rng.random(N) * 2 - 1) * em['planarvar']
    d = np.stack([np.sin(decl) * np.cos(planar), np.sin(decl) * np.sin(planar), np.cos(decl)], 1) @ R.T
    speed = em['speed'] + (rng.random(N) * 2 - 1) * em['speedvar']
    life = max(em['life'], 0.05)
    age = rng.random(N) * life
    pos = origin + d * (speed * age)[:, None]
    if grav is not None:
        pos += grav[0] * (grav[1] * 0.5 * age * age)[:, None]
    u = age / life
    sc = np.interp(u, np.linspace(0, 1, len(scales)), scales) if len(scales) > 1 else scales[0]
    size = (em['radius'] + (rng.random(N) * 2 - 1) * em['radiusvar']) * sc * s
    if cmod:
        c1, c2, c3 = cmod['c']
        col = np.where((u < cmod['fade_in'])[:, None], c1 + (c2 - c1) * (u / max(cmod['fade_in'], 1e-6))[:, None],
                       np.where((u > cmod['fade_out'])[:, None],
                                c2 + (c3 - c2) * ((u - cmod['fade_out']) / max(1 - cmod['fade_out'], 1e-6))[:, None], c2))
    else:
        col = np.ones((N, 4))
    return pos, np.abs(size), np.clip(col, 0, 1), d, speed * life


def colour_of(tex, info, grey_im, src_im, uv, vcol):
    """Bottled Shaders' Effect.hlsl: colour = BaseColor x vertex colour x texture; GreyscaleToColor samples the palette
    at (texture G, red of BaseColor x vertex colour) times the base colour scale; GreyscaleToAlpha samples it at
    (texture alpha, alpha). Base alpha taken as 1 (animated in these meshes)."""
    uv2 = uv * info['uvscale'] + info['uvoff']
    px = sample(src_im, uv2) if src_im is not None else np.ones((len(uv), 4))
    mul = info['base'][:3] * (vcol[:, :3] if info['vertex_colors'] else 1.0)
    rgb = px[:, :3] * mul
    alpha = (np.ones(len(uv)) if info['pal_alpha'] else px[:, 3]) * (vcol[:, 3] if info['vertex_colors'] else 1.0)
    if info['pal_alpha'] and grey_im is not None:
        alpha = sample(grey_im, np.stack([px[:, 3], alpha], 1))[:, 3]
    if info['pal_color'] and grey_im is not None:
        rgb = sample(grey_im, np.stack([px[:, 1], np.clip(mul[:, 0], 0, 1)], 1))[:, :3] * info['scale']
    return rgb, alpha


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        y = np.linspace(0, 1, h)[:, None]
        sky, ground = np.array([0.20, 0.22, 0.26]), np.array([0.10, 0.10, 0.09])
        self.img = (sky * (1 - y) + ground * y)[:, None, :].repeat(w, 1).astype(np.float64)
        self.prims = []

    def tri(self, pts, uv, vcol, depth, info, tex):
        self.prims.append((depth, pts, uv, vcol, info, tex))

    def draw(self):
        self.prims.sort(key=lambda p: -p[0])
        for _, pts, uv, vcol, info, tex in self.prims:
            x, y = pts[:, 0], pts[:, 1]
            x0, x1 = int(max(0, np.floor(x.min()))), int(min(self.w - 1, np.ceil(x.max())))
            y0, y1 = int(max(0, np.floor(y.min()))), int(min(self.h - 1, np.ceil(y.max())))
            if x1 < x0 or y1 < y0:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            det = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
            if abs(det) < 1e-9:
                continue
            l1 = ((gx - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (gy - y[0])) / det
            l2 = ((x[1] - x[0]) * (gy - y[0]) - (gx - x[0]) * (y[1] - y[0])) / det
            l0 = 1 - l1 - l2
            inside = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
            if not inside.any():
                continue
            w = np.stack([l0[inside], l1[inside], l2[inside]], 1)
            suv = w @ uv
            scol = w @ vcol
            rgb, a = colour_of(None, info, tex[1], tex[0], suv, scol)
            a = np.clip(a, 0, 1)[:, None]
            ys, xs = gy[inside].astype(int), gx[inside].astype(int)
            dst = self.img[ys, xs]
            if info['additive']:
                self.img[ys, xs] = dst + rgb * a
            else:
                self.img[ys, xs] = dst * (1 - a) + rgb * a
        return np.clip(self.img, 0, 1)


def render(n, tex, size, rng):
    xf, billboard = world_transforms(n)
    att = rb.attached(n)
    cam_pts = []
    items = []
    for k in sorted(att):
        if n.btype(k) not in DRAWN or k not in xf:
            continue
        b = n.blocks[k]
        sh, al = rb.shape_refs(b)
        if sh < 0 or n.btype(sh) != 'BSEffectShaderProperty':
            continue
        info = shader_info(n, sh, al)
        src_im = tex.get(info['src']) if info['src'] else None
        grey_im = tex.get(info['grey']) if info['grey'] else None
        t, R, s = xf[k]
        typ = n.btype(k)
        if typ == 'BSTriShape':
            v = shape_vertices(b)
            if v is None:
                continue
            pos, uv, col, tris = v
            wp = (pos * s) @ R.T + t
            items.append(('tri', wp, uv, col, tris, info, (src_im, grey_im), k in billboard))
            cam_pts.append(wp)
        else:
            pr = particles(n, k, xf, rng, 48 if typ == 'NiParticleSystem' else 10)
            if pr is None:
                continue
            items.append(('psys' if typ == 'NiParticleSystem' else 'strip', pr, info, (src_im, grey_im)))
            cam_pts.append(pr[0])
    if not cam_pts:
        return None
    allp = np.concatenate(cam_pts)
    centre = np.median(allp, 0)
    radius = max(np.percentile(np.linalg.norm(allp - centre, axis=1), 85), 40.0)    # frame the body, not strays
    # camera: in front-right, a little above, looking at the centre; +Z up
    eye = centre + np.array([1.0, -1.6, 0.55]) / np.linalg.norm([1.0, -1.6, 0.55]) * radius * 2.6
    fwd = centre - eye
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, np.array([0, 0, 1.0]))
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    f = size * 1.15

    def project(p):
        rel = p - eye
        z = rel @ fwd
        x = rel @ right
        y = rel @ up
        z = np.maximum(z, 1e-3)
        return np.stack([size / 2 + x / z * f, size / 2 - y / z * f], 1), z

    cv = Canvas(size, size)
    for it in items:
        if it[0] == 'tri':
            _, wp, uv, col, tris, info, texs, bb = it
            if bb:                                               # billboard: face the camera about its centre
                c = wp.mean(0)
                loc = wp - c
                wp = c + loc[:, 0:1] * right + loc[:, 1:2] * up
            sp, z = project(wp)
            for tri in tris:
                cv.tri(sp[tri], uv[tri], col[tri], z[tri].mean(), info, texs)
        else:
            kind, (pos, sz, col, d, travel), info, texs = it
            for i in range(len(pos)):
                if kind == 'psys':
                    corners = pos[i] + np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]]) @ np.stack([right, up]) * sz[i]
                    quv = np.array([[0, 1], [1, 1], [1, 0], [0, 0]], float)
                else:                                            # a ribbon along the path, as wide as the radius
                    a = pos[i] - d[i] * travel[i] * 0.35
                    side = np.cross(d[i], fwd)
                    side /= np.linalg.norm(side) + 1e-9
                    corners = np.array([a - side * sz[i], pos[i] - side * sz[i], pos[i] + side * sz[i], a + side * sz[i]])
                    quv = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
                sp, z = project(corners)
                vc = np.repeat(col[i][None], 4, 0)
                for tri in ((0, 1, 2), (0, 2, 3)):
                    cv.tri(sp[list(tri)], quv[list(tri)], vc[list(tri)], z[list(tri)].mean(), info, texs)
    return (cv.draw() * 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--modlist', default=r'E:\Zenderal')
    ap.add_argument('--profile', default='Ultra')
    ap.add_argument('--out', required=True)
    ap.add_argument('--size', type=int, default=420)
    ap.add_argument('--cache', default=os.path.join(tempfile.gettempdir(), 'rage-preview-tex'))
    a = ap.parse_args()
    tex = Textures(a.modlist, a.profile, a.cache)
    blood = rb.build(a.modlist)
    live = os.path.join(a.modlist, 'mods', rb.PC_MOD, 'meshes', 'KittyClass_DarkWarrior')
    S = a.size
    sheet = Image.new('RGB', (2 * S + 24, len(rr.MESHES) * (S + 30) + 40), (30, 30, 30))
    dr = ImageDraw.Draw(sheet)
    dr.text((8, 8), 'left: current (red/orange recolour)   right: blood re-skin   (approximate still, see tool doc)', fill=(230, 230, 230))
    y = 30
    for name in rr.MESHES:
        rng = np.random.default_rng(7)
        cur = nifse.Nif(open(os.path.join(live, name), 'rb').read())
        im1 = render(cur, tex, S, rng)
        rng = np.random.default_rng(7)
        im2 = render(nifse.Nif(blood[name][0]), tex, S, rng)
        dr.text((8, y), f'{name}  -  {LABELS.get(name, "")}', fill=(230, 230, 230))
        for i, im in enumerate((im1, im2)):
            if im is not None:
                sheet.paste(Image.fromarray(im), (8 + i * (S + 8), y + 16))
        y += S + 30
        print(name, 'rendered')
    sheet.save(a.out)
    print(a.out)


if __name__ == '__main__':
    main()
