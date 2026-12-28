"""The Unsent's ritual pentagram (curator 2026-12-04: "can we place ritual sites? like pentagrams on the ground where
the Unsent are trying to raise an undead?"): textures and two meshes, written into the Necromancers MO2 mod (not
committed; rerun this after a Patch Collection or mod-folder rebuild).

  * textures\\Zenderal\\Necromancers\\RitualPentagram.dds    diffuse: dried blood, alpha = the painted lines
    textures\\Zenderal\\Necromancers\\RitualPentagram_g.dds  glow map: the same lines (the mesh's emissive colour tints it)
    textures\\Zenderal\\Necromancers\\RitualPentagram_n.dds  flat normal
  * meshes\\Zenderal\\Necromancers\\RitualPentagram.nif      the painted circle, a faint ember glow (always there)
    meshes\\Zenderal\\Necromancers\\RitualPentagramLit.nif   the same quad blazing: the ritual running (ZNC_RitualScript
                                                            places it over the painted one while a caster lives)

The quad is the shape of Enderal's own floor rune (Eldritch Blood Marking, meshes\\enderal\\magic\\eldritchrunemarked.nif:
one 512-unit plane, glow shader, alpha blended 237): its shader block and alpha property are copied, then the
emissive colour (Enderal's is green, baked into the mesh: why the textures alone could not do) and multiple, the
size (PENTA_HALF, inside the camp's ritual ring, spherecircleruined.nif's r 148) and the flags (no specular, no
shadow casting) are ours. The eight glyphs in the band between the two circles are cut from that rune's own texture
(alpha mask above GLYPH_LEVEL, components whose centre is off the letter's dropped: the arcs), so the circle reads
in Enderal's script.
The painted lines are generated (distance fields, 2x supersampled): an inverted pentagram on the inner circle, two
rings, hand-painted (the drawing wobbles, the stroke swells), pools and spatter, so the paint reads as blood.

Usage:  python -I 05-build-ritual-assets.py [--preview <dir>]
"""
import importlib.util
import json
import math
import os
import random
import shutil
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
sys.path.insert(0, TOOLS['pynifly'])
from pyn.pynifly import NifFile, BSTriShapeBuf, PynBufferTypes, ShaderFlags1, ShaderFlags2  # noqa: E402

SRC_MESH = ('E - Meshes.bsa', 'meshes\\enderal\\magic\\eldritchrunemarked.nif')
SRC_GLYPHS = ('E - Textures2.bsa', 'textures\\enderal\\effects\\eldritchbloodrunemarked.dds')
MESH_DIR = 'Zenderal\\Necromancers'
MESHES = {'RitualPentagram.nif': 1.6, 'RitualPentagramLit.nif': 7.0}     # file -> emissive multiple
TEX = {'d': 'textures\\Zenderal\\Necromancers\\RitualPentagram.dds',
       'g': 'textures\\Zenderal\\Necromancers\\RitualPentagram_g.dds',
       'n': 'textures\\Zenderal\\Necromancers\\RitualPentagram_n.dds'}
PENTA_HALF = 145.0               # units: the quad's half-size (the ring's metal stands at r 148, its candles at 165)
EMISSIVE = (1.0, 0.16, 0.08)     # crimson ember
SIZE = 1024
SS = 2                           # supersampling
SEED = 20261204
WOBBLE = (3.0, 0.7)              # units: the hand's slow drift and its tremor
# glyph centres in the source texture (px, 1024): the eight letters round Enderal's Eldritch Blood Marking
GLYPHS = [(510, 112), (800, 228), (918, 515), (800, 812), (514, 902), (226, 792), (100, 515), (222, 226)]
GLYPH_CROP = 66                  # half-size of each crop
GLYPH_LEVEL = 0.8                # the letters are solid (alpha ~1); the source's arcs and haze stay below this
GLYPH_NEAR = 36                  # a kept component's centroid lies this close to the crop's centre (px)


def bsa_module():
    spec = importlib.util.spec_from_file_location('_bsa', os.path.join(REPO, 'src', 'Prophecy', 'tools', '_bsa.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def from_bsa(bsa, path, out):
    B = bsa_module()
    data, listing = B.listing(os.path.join(DATA, bsa))
    hit = [k for k in listing if k.lower() == path.lower()]
    assert hit, (bsa, path)
    with open(out, 'wb') as fh:
        fh.write(B.read(data, listing[hit[0]]))
    return out


def dds_to_png(dds, tmp):
    r = subprocess.run([TEXCONV, '-nologo', '-y', '-ft', 'png', '-o', tmp, dds], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    return os.path.join(tmp, os.path.splitext(os.path.basename(dds))[0] + '.png')


def components(mask):
    """Connected components (4-neighbour) of a small boolean array: list of index arrays."""
    seen = np.zeros_like(mask, dtype=bool)
    h, w = mask.shape
    out = []
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        stack, pts = [(y0, x0)], []
        seen[y0, x0] = True
        while stack:
            y, x = stack.pop()
            pts.append((y, x))
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not seen[yy, xx]:
                    seen[yy, xx] = True
                    stack.append((yy, xx))
        out.append(np.array(pts))
    return out


def cut_glyphs(tmp):
    png = dds_to_png(from_bsa(*SRC_GLYPHS, os.path.join(tmp, 'glyphs.dds')), tmp)
    a = np.asarray(Image.open(png).convert('RGBA')).astype(np.float32)[..., 3] / 255.0
    out = []
    for cx, cy in GLYPHS:
        crop = a[cy - GLYPH_CROP:cy + GLYPH_CROP, cx - GLYPH_CROP:cx + GLYPH_CROP]
        keep = np.zeros_like(crop)
        n = crop.shape[0]
        for pts in components(crop > GLYPH_LEVEL):
            if len(pts) < 25:
                continue
            cy0, cx0 = pts[:, 0].mean(), pts[:, 1].mean()
            if math.hypot(cy0 - n / 2, cx0 - n / 2) > GLYPH_NEAR:
                continue                         # an arc of the source's circles, not the letter
            ys, xs = pts[:, 0], pts[:, 1]
            keep[ys, xs] = 1.0
        assert keep.sum() > 300, ('glyph lost', cx, cy, keep.sum())
        # grow the kept pixels by one so the soft edge comes along, take the source alpha there
        grown = keep.copy()
        grown[1:, :] = np.maximum(grown[1:, :], keep[:-1, :])
        grown[:-1, :] = np.maximum(grown[:-1, :], keep[1:, :])
        grown[:, 1:] = np.maximum(grown[:, 1:], keep[:, :-1])
        grown[:, :-1] = np.maximum(grown[:, :-1], keep[:, 1:])
        out.append(crop * grown)
    return out


def noise(rng, size, cells):
    """Smooth value noise in 0..1 (bilinear-upsampled random grid)."""
    g = (rng.random((cells, cells)) * 255).astype(np.uint8)
    return np.asarray(Image.fromarray(g).resize((size, size), Image.BICUBIC)).astype(np.float32) / 255.0


def paint(glyphs):
    n = SIZE * SS
    rng = np.random.default_rng(SEED)
    pr = random.Random(SEED)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    c = n / 2.0
    dx, dy = xx - c, yy - c
    rad = np.sqrt(dx * dx + dy * dy)
    px = n / 2.0 / PENTA_HALF                            # px per unit
    aa = 1.2 * SS

    def soft(d, half):
        return np.clip((half - d) / aa + 0.5, 0.0, 1.0)

    # a painted hand: the whole drawing wobbles (low-frequency displacement) and the stroke swells and thins
    wx = (noise(rng, n, 8) - 0.5) * WOBBLE[0] * px + (noise(rng, n, 40) - 0.5) * WOBBLE[1] * px
    wy = (noise(rng, n, 8) - 0.5) * WOBBLE[0] * px + (noise(rng, n, 40) - 0.5) * WOBBLE[1] * px
    X, Y = xx + wx, yy + wy
    radw = np.sqrt((X - c) ** 2 + (Y - c) ** 2)
    swell = 0.7 + 0.6 * noise(rng, n, 22)
    lines = np.zeros((n, n), np.float32)
    R_OUT, R_OUT2, R_IN = 136 * px, 127 * px, 100 * px  # units -> px: the outer double ring, the star's circle
    lines = np.maximum(lines, soft(np.abs(radw - R_OUT), 2.8 * px / 2 * swell))
    lines = np.maximum(lines, soft(np.abs(radw - R_OUT2), 1.3 * px / 2 * swell))
    lines = np.maximum(lines, soft(np.abs(radw - R_IN), 2.2 * px / 2 * swell))
    # the inverted pentagram on the inner circle: one point "down" in image space
    pts = [(c + R_IN * math.cos(math.radians(90 + 72 * k)), c + R_IN * math.sin(math.radians(90 + 72 * k)))
           for k in range(5)]
    for k in range(5):
        (ax, ay), (bx, by) = pts[k], pts[(k + 2) % 5]
        vx, vy = bx - ax, by - ay
        L2 = vx * vx + vy * vy
        t = np.clip(((X - ax) * vx + (Y - ay) * vy) / L2, 0, 1)
        d = np.sqrt((X - ax - t * vx) ** 2 + (Y - ay - t * vy) ** 2)
        lines = np.maximum(lines, soft(d, 2.6 * px / 2 * swell))
    # small circles where the star touches its ring
    for ax, ay in pts:
        d = np.sqrt((X - ax) ** 2 + (Y - ay) ** 2)
        lines = np.maximum(lines, soft(np.abs(d - 7.0 * px), 1.2 * px / 2 * swell))
    # the glyphs, fitted to the band between the rings, upright to the centre (read from outside the circle)
    band = (R_OUT2 + R_IN) / 2.0
    gh = (R_OUT2 - R_IN) * 0.74
    for k, g in enumerate(glyphs):
        ys_, xs_ = np.nonzero(g > 0.05)
        g = g[ys_.min():ys_.max() + 1, xs_.min():xs_.max() + 1]
        sc = gh / max(g.shape)
        im = Image.fromarray((g * 255).astype(np.uint8))
        im = im.resize((max(1, int(g.shape[1] * sc)), max(1, int(g.shape[0] * sc))), Image.LANCZOS)
        ang = 90 + 45 * k + 22.5                          # between the star's points
        im = im.rotate(-(ang - 90) + 180, resample=Image.BICUBIC, expand=True)
        gx = c + band * math.cos(math.radians(ang)) - im.width / 2
        gy = c + band * math.sin(math.radians(ang)) - im.height / 2
        arr = np.asarray(im).astype(np.float32) / 255.0
        x0, y0 = int(round(gx)), int(round(gy))
        lines[y0:y0 + arr.shape[0], x0:x0 + arr.shape[1]] = np.maximum(lines[y0:y0 + arr.shape[0], x0:x0 + arr.shape[1]], arr)
    # pools where the brush stopped, and spatter round the strokes
    ys, xs = np.nonzero(lines > 0.9)
    paint_extra = np.zeros_like(lines)
    for _ in range(55):
        i = pr.randrange(len(ys))
        x0, y0 = float(xs[i]), float(ys[i])
        rx, ry = pr.uniform(1.6, 3.6) * px, pr.uniform(1.2, 2.6) * px
        a = pr.uniform(0, math.pi)
        r0, r1 = int(max(0, y0 - rx - 3)), int(min(n, y0 + rx + 4))
        c0, c1 = int(max(0, x0 - rx - 3)), int(min(n, x0 + rx + 4))
        sx, sy = X[r0:r1, c0:c1] - x0, Y[r0:r1, c0:c1] - y0
        u = (sx * math.cos(a) + sy * math.sin(a)) / rx
        v = (-sx * math.sin(a) + sy * math.cos(a)) / ry
        d = (np.sqrt(u * u + v * v) - 1.0) * min(rx, ry)
        paint_extra[r0:r1, c0:c1] = np.maximum(paint_extra[r0:r1, c0:c1], soft(d, 0.0) * 0.9)
    for _ in range(260):
        i = pr.randrange(len(ys))
        a = pr.uniform(0, 2 * math.pi)
        dist = pr.uniform(2, 11) * px
        x0, y0 = xs[i] + dist * math.cos(a), ys[i] + dist * math.sin(a)
        rr = pr.uniform(0.2, 0.8) * px
        r0, r1 = int(max(0, y0 - rr - 3)), int(min(n, y0 + rr + 4))
        c0, c1 = int(max(0, x0 - rr - 3)), int(min(n, x0 + rr + 4))
        d = np.sqrt((xx[r0:r1, c0:c1] - x0) ** 2 + (yy[r0:r1, c0:c1] - y0) ** 2)
        paint_extra[r0:r1, c0:c1] = np.maximum(paint_extra[r0:r1, c0:c1], soft(d, rr) * pr.uniform(0.5, 0.9))
    mask = np.maximum(lines, paint_extra)
    # uneven paint: the brush runs thin in places
    wear = 0.55 + 0.45 * noise(rng, n, 48) * 0.6 + 0.45 * noise(rng, n, 160) * 0.4
    alpha = np.clip(mask * np.clip(wear * 1.25, 0, 1), 0, 1) * (rad < n / 2 - 2).astype(np.float32)
    # dried blood: dark red-brown, a little brighter where the paint pooled
    shade = 0.55 + 0.45 * noise(rng, n, 90)
    rgb = np.stack([0.30 + 0.16 * shade, 0.03 + 0.03 * shade, 0.025 + 0.02 * shade], -1)
    diffuse = np.dstack([rgb, alpha[..., None]])
    glow = np.clip(lines * (0.55 + 0.45 * noise(rng, n, 64)), 0, 1)   # the pools and spatter do not glow
    return diffuse, glow


def save_rgba(arr, path):
    img = Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA' if arr.shape[-1] == 4 else 'RGB')
    img = img.resize((SIZE, SIZE), Image.LANCZOS)
    img.save(path)
    return path


def to_dds(png, dds_rel, fmt, tmp):
    out_dir = os.path.join(tmp, 'dds')
    os.makedirs(out_dir, exist_ok=True)
    r = subprocess.run([TEXCONV, '-nologo', '-y', '-f', fmt, '-m', '0', '-o', out_dir, png], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    built = os.path.join(out_dir, os.path.splitext(os.path.basename(png))[0] + '.dds')
    dst = os.path.join(DEPLOY, dds_rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(built, dst)
    return dst


def build_mesh(src_nif, out_path, mult):
    src = NifFile(src_nif)
    s = src.shapes[0]
    assert len(s.verts) == 4 and s.has_alpha_property, 'unexpected source rune mesh'
    h = PENTA_HALF
    verts = [(-h, -h, 0.0), (h, -h, 0.0), (h, h, 0.0), (-h, h, 0.0)]
    uvs = [(0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0)]          # Enderal's quad's own UV layout
    dst = NifFile()
    dst.initialize('SKYRIMSE', out_path, 'BSFadeNode', os.path.splitext(os.path.basename(out_path))[0])
    props = BSTriShapeBuf()
    props.bufType = PynBufferTypes.BSTriShapeBufType
    o = dst.createShapeFromData('RitualPentagram', verts, [(0, 1, 2), (2, 3, 0)], uvs, [(0.0, 0.0, 1.0)] * 4,
                                props=props)
    s.shader.properties.copyto(o.shader.properties)
    p = o.shader.properties
    p.bufType = PynBufferTypes.BSLightingShaderPropertyBufType
    assert p.Shader_Type == 2 and p.Shader_Flags_2 & ShaderFlags2.GLOW_MAP, 'source is not a glow shader'
    p.Shader_Flags_1 = p.Shader_Flags_1 & ~ShaderFlags1.SPECULAR & ~ShaderFlags1.CAST_SHADOWS
    p.Shader_Flags_2 = p.Shader_Flags_2 & ~ShaderFlags2.ENVMAP_LIGHT_FADE
    for i, v in enumerate(EMISSIVE):
        p.Emissive_Color[i] = v
    p.Emissive_Color[3] = 1.0
    p.Emissive_Mult = mult
    o.save_shader_attributes()
    o.set_texture('Diffuse', TEX['d'])
    o.set_texture('Normal', TEX['n'])
    o.set_texture('Glow', TEX['g'])
    o.has_alpha_property = True
    s.alpha_property.properties.copyto(o.alpha_property.properties)
    o.save_alpha_property()
    dst.save()
    back = NifFile(out_path)
    b = back.shapes[0]
    assert len(b.verts) == 4 and abs(max(v[0] for v in b.verts) - h) < 0.01, 'size'
    assert b.has_alpha_property and b.alpha_property.properties.flags == s.alpha_property.properties.flags, 'alpha'
    t = b.textures
    assert t['Diffuse'].lower() == TEX['d'].lower() and t['Glow'].lower() == TEX['g'].lower(), t
    bp = b.shader.properties
    assert abs(bp.Emissive_Mult - mult) < 1e-4 and abs(bp.Emissive_Color[1] - EMISSIVE[1]) < 1e-4, 'emissive'
    return out_path


def main():
    preview = None
    if '--preview' in sys.argv:
        preview = sys.argv[sys.argv.index('--preview') + 1]
        os.makedirs(preview, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix='znc_ritual_')
    glyphs = cut_glyphs(tmp)
    diffuse, glow = paint(glyphs)
    d_png = save_rgba(diffuse, os.path.join(tmp, 'RitualPentagram.png'))
    g_png = save_rgba(np.dstack([glow] * 3), os.path.join(tmp, 'RitualPentagram_g.png'))
    n_png = os.path.join(tmp, 'RitualPentagram_n.png')
    Image.new('RGB', (256, 256), (128, 128, 255)).save(n_png)
    if preview:
        # the paint over a stand-in ground, and the glow alone, for a look before anything is deployed
        d = np.asarray(Image.open(d_png)).astype(np.float32) / 255.0
        ground = np.ones((SIZE, SIZE, 3), np.float32) * np.array([0.33, 0.30, 0.24])
        comp = ground * (1 - d[..., 3:]) + d[..., :3] * d[..., 3:]
        Image.fromarray((comp * 255).astype(np.uint8)).save(os.path.join(preview, 'pentagram_on_ground.png'))
        gl = np.asarray(Image.open(g_png)).astype(np.float32) / 255.0
        lit = np.clip(comp + gl * np.array(EMISSIVE) * 0.9, 0, 1)
        Image.fromarray((lit * 255).astype(np.uint8)).save(os.path.join(preview, 'pentagram_lit.png'))
        print('previews ->', preview)
        if '--no-deploy' in sys.argv:
            return
    written = [to_dds(d_png, TEX['d'], 'BC7_UNORM', tmp), to_dds(g_png, TEX['g'], 'BC1_UNORM', tmp),
               to_dds(n_png, TEX['n'], 'BC1_UNORM', tmp)]
    src_nif = from_bsa(*SRC_MESH, os.path.join(tmp, 'eldritchrunemarked.nif'))
    for name, mult in MESHES.items():
        out = os.path.join(DEPLOY, 'meshes', MESH_DIR, name)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        tmp_out = os.path.join(tmp, name)
        build_mesh(src_nif, tmp_out, mult)
        shutil.copyfile(tmp_out, out)
        written.append(out)
    for w in written:
        print('wrote', w, os.path.getsize(w))


if __name__ == '__main__':
    main()
