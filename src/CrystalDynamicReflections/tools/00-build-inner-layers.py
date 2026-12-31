r"""Build the crystals' own inner-layer textures for `Zenderal - Crystal Reflections`.

Why (2026-12-09): Enderal's crystals are multi-layer parallax shapes whose INNER layer is a landscape
texture, `textures\landscape\mountains\MountainSlab01.dds`. Bottled Shaders' `Lighting.hlsl` (MULTI_LAYER_PARALLAX
block) sets the surface colour to `lerp(diffuse, innerLayer, (1 - diffuse alpha) * facing)`, and the crystal
diffuses have alpha ~0.22 on average, so ~78% of every crystal shows the inner layer. In this list that texture
is Vanaheimr Mountains' grey-brown rock: the crystals read as matte stone however their reflections are set.

This writes one inner layer per crystal colour, made from that crystal's own winning diffuse: its colour
saturated and brightened (the "glowing glass" interior the curator asked for: "glowing shards of crystal"),
blurred so it reads as depth under the facets, with inner veins from the diffuse's own luminance; alpha is the
parallax depth (the shader offsets the inner UVs by thickness x alpha), varied so the inside has layers.

Output paths are fixed-length (47 characters, as `MountainSlab01`'s) so `01` can swap them in place:
`textures\zenderal\crystals\CrystalInner_<xxx>.dds`.

Usage:  python 00-build-inner-layers.py        (then run 01)
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'SettingsApplier', 'tools', 'capture'))
import bsa  # noqa: E402

Z = 'E:/Zenderal'
DATA = Z + '/Stock Game/Data/'
PROFILE = 'Ultra'
MOD = 'Zenderal - Crystal Reflections'
ARCHIVES = ['E - Update.bsa', 'E - Textures2.bsa', 'E - Textures1.bsa'] + \
    [f'Skyrim - Textures{i}.bsa' for i in range(8, -1, -1)]

# crystal diffuse -> suffix of its inner layer
INNER = {
    'textures\\enderal\\dungeons\\crystals\\pinkcrystal01.dds': 'pnk',
    'textures\\enderal\\dungeons\\crystals\\greencrystal01.dds': 'grn',
    'textures\\enderal\\dungeons\\crystals\\redcrystal01v2.dds': 'red',
    'textures\\enderal\\dungeons\\crystals\\purplecrystal01.dds': 'prp',
    'textures\\dungeons\\azurasstar\\azuracrystal01.dds': 'azr',
}
OLD_INNER = 'textures\\landscape\\mountains\\mountainslab01.dds'


def inner_path(suffix):
    p = 'textures\\zenderal\\crystals\\CrystalInner_' + suffix + '.dds'
    assert len(p) == len(OLD_INNER), (p, len(p))
    return p


# Look: interior luminance target and saturation boost.
TARGET_LUMA = 0.20   # round 10 (round 8-9: 0.30 read flat bright; round 7: 0.22)
BLUR = 0.8           # round 8: was 6, which wiped the interior detail
TARGET_LUMA_OLD = 0.40   # round 6: 0.55 blew the crystals out, no facet contrast
SATURATION = 2.0
SIZE = 512


# Round 19 (2026-12-09): the alpha's pale lilac came from the stock MLP shader blending each crystal with its
# inner layer (MountainSlab01, grey rock) by view angle x (1 - diffuse alpha). Bottled can't sample the glow map
# in MLP, so the crystals run the Glow shader (tools/01) on a SKIN that bakes that blend in: diffuse lerped toward
# the blurred rock by SKIN_INNER x (1 - alpha), alpha 1.
SKIN_INNER = 0.70          # mean view-angle term of the MLP blend


def skin_path(suffix):
    return r'textures\zenderal\crystals\CrystalSkin_' + suffix + '.dds'


INNER_SOURCE = 'enderal'   # round 20; 'built' = rounds 5-19's generated interiors
SKIN_LIFT = 0.45           # screen toward a pale tint of the crystal's own colour
SKIN_CONTRAST = 0.6        # local contrast kept (1 = all)


def build_skin(diffuse, rock):
    # First try (rock blend, the MLP's view-angle mix) came out muddy brown in the preview: the alpha's pale lilac
    # is not the inner rock. Instead: the crystal lifted toward a pale tint of its own mean colour, contrast
    # compressed so the dark mottling softens; the glow map's cracks (tools/01 glow shader) stay on top.
    a = diffuse[..., 3:4]
    rgb = diffuse[..., :3]
    mean = rgb.reshape(-1, 3).mean(0)
    rgb = mean + (rgb - mean) * SKIN_CONTRAST
    tint = 0.55 + 0.45 * mean / max(1e-6, float(mean.max()))      # pale version of the hue
    rgb = 1 - (1 - np.clip(rgb, 0, 1)) * (1 - SKIN_LIFT * tint)
    return np.concatenate([np.clip(rgb, 0, 1), np.ones_like(a)], -1)


def texconv():
    tools = json.load(open(os.path.join(HERE, '..', '..', '..', '.claude', 'config', 'tools.json')))
    p = os.path.join(os.path.dirname(tools['xedit']), 'Edit Scripts', 'Texconvx64.exe')
    assert os.path.isfile(p), p
    return p


def run(args):
    r = subprocess.run([texconv(), '-nologo', '-y'] + args, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def winner(rel):
    mods = [l[1:].strip() for l in open(f'{Z}/profiles/{PROFILE}/modlist.txt', encoding='utf-8')
            if l.startswith('+') and l[1:].strip() != MOD]
    for m in mods:
        p = os.path.join(Z, 'mods', m, rel)
        if os.path.isfile(p):
            return m, open(p, 'rb').read()
    for b in ARCHIVES:
        d = tempfile.mkdtemp()
        got = bsa.extract(DATA + b, '^' + re.escape(rel.lower()) + '$', d)
        if got:
            data = open(os.path.join(d, os.path.basename(rel.lower())), 'rb').read()
            shutil.rmtree(d)
            return b, data
        shutil.rmtree(d)
    raise SystemExit('not found: ' + rel)


def load(raw):
    from PIL import Image
    d = tempfile.mkdtemp()
    s = os.path.join(d, 's.dds')
    open(s, 'wb').write(raw)
    run(['-ft', 'png', '-f', 'R8G8B8A8_UNORM', '-m', '1', '-o', d, s])
    img = Image.open(os.path.join(d, 's.png')).convert('RGBA').resize((SIZE, SIZE), Image.LANCZOS)
    shutil.rmtree(d)
    return np.asarray(img, np.float32) / 255.0


def blur(a, r):
    from PIL import Image, ImageFilter
    img = Image.fromarray(np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8))
    return np.asarray(img.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255.0


def build(diffuse):
    rgb = diffuse[..., :3]
    luma = rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    # Saturate around the luminance, then scale to the target brightness.
    sat = luma[..., None] + (rgb - luma[..., None]) * SATURATION
    sat = np.clip(sat, 0, None)
    # Round 8 (curator's reference: fractured interiors with sharp facets): almost no blur, and the
    # crystal's own fine detail (high-pass of its luminance) as bright fracture lines.
    soft = blur(np.clip(sat, 0, 1), BLUR)
    detail = luma - blur(luma, 4)
    lo, hi = np.percentile(detail, 5), np.percentile(detail, 99)
    veins = np.clip((detail - lo) / max(1e-6, hi - lo), 0, 1) ** 1.5
    col = soft * (0.45 + 1.3 * veins[..., None])
    m = float((col @ np.array([0.2126, 0.7152, 0.0722], np.float32)).mean())
    col = np.clip(col * (TARGET_LUMA / max(m, 1e-4)), 0, 1)
    # Depth: varied, so fractures sit at different depths; bright fractures near the surface.
    base = blur(luma, 2) / max(1e-6, float(luma.max()))
    depth = 0.2 + 0.8 * np.clip(1.0 - base, 0, 1) * (1.0 - 0.5 * veins)
    return np.concatenate([col, np.clip(depth, 0, 1)[..., None]], -1)


def write(rgba, out):
    from PIL import Image
    os.makedirs(os.path.dirname(out), exist_ok=True)
    d = tempfile.mkdtemp()
    png = os.path.join(d, os.path.splitext(os.path.basename(out))[0] + '.png')
    Image.fromarray(np.clip(rgba * 255 + 0.5, 0, 255).astype(np.uint8), 'RGBA').save(png)
    run(['-f', 'BC7_UNORM', '-sepalpha', '-m', '0', '-o', os.path.dirname(out), png])
    shutil.rmtree(d)
    made = os.path.join(os.path.dirname(out), os.path.splitext(os.path.basename(out))[0] + '.DDS')
    os.replace(made, out)              # texconv writes .DDS; keep the exact name
    assert os.path.isfile(out), out


def main():
    root = f'{Z}/mods/{MOD}'
    rock_who, rock_raw = winner(OLD_INNER)
    if INNER_SOURCE == 'enderal':
        d = tempfile.mkdtemp()
        got = bsa.extract(DATA + 'E - Textures1.bsa', '^' + re.escape(OLD_INNER) + '$', d)
        assert got == [OLD_INNER], got
        enderal_slab = open(os.path.join(d, os.path.basename(OLD_INNER)), 'rb').read()
        shutil.rmtree(d)
    rock = load(rock_raw)
    for diff, suf in INNER.items():
        who, raw = winner(diff)
        out = os.path.join(root, inner_path(suf).replace('\\', '/'))
        if INNER_SOURCE == 'enderal':
            # Round 20: Enderal's own MountainSlab01 (E - Textures1.bsa), byte for byte, full resolution: the
            # stock crystal's inner layer before Vanaheimr Mountains (2026-08-01) replaced it with smooth brown rock.
            os.makedirs(os.path.dirname(out), exist_ok=True)
            open(out, 'wb').write(enderal_slab)
            rgba = load(raw)
        else:
            rgba = build(load(raw))
            write(rgba, out)
        print(f'{inner_path(suf)}  <- {diff} ({who})  mean rgb {rgba[..., :3].mean((0, 1)).round(3)}')
        skin = build_skin(load(raw), rock)
        write(skin, os.path.join(root, skin_path(suf).replace(os.sep, '/')))
        print(f'{skin_path(suf)}  <- {diff} + {OLD_INNER} ({rock_who})  mean rgb {skin[..., :3].mean((0, 1)).round(3)}')


if __name__ == '__main__':
    main()
