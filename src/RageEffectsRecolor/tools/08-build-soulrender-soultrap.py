"""Soulrender's soul-trap look, recoloured dark red at half opacity (curator 2026-12-08, 20:05: "can we just recolor the
soultrap effect to a dark red opacity 50%"; the first build, the meshes through the blood re-skin, "doesn't look good").

Vanilla's soul trap draws two meshes on the target: `Magic\\SoulTrapTargetEffects.nif` (art 0506D6: violet light rays,
a glow and dark wisps round the body) and `Magic\\SoulTrapTargetPointFX.nif` (art 0531AE: the strip stream flying to the
caster, what Whisper plays through SoulTrapPVFX01). Both read from `Skyrim - Meshes1.bsa` and left as they are - textures,
blends, animation - except that every effect shader's palette becomes our `textures\\zenderal\\rage\\gradsoulred(02).dds`
(the winning GradVioBright / GradSoulTrap01 with its RGB replaced by a dark-red ramp along U and its alpha halved) and a
shape that does not read its alpha from the palette gets base alpha x0.5. Written as our own
`meshes\\Zenderal\\Rage\\SoulrenderSoul.nif` / `SoulrenderStream.nif` into both mods. tools/02 writes the art records
(000806 / 000807) and the shader (000808, SoulTrapFXShader in dark red at half alpha); the Rage DLL (1.18.0,
`targetArts` / `targetShaders` in the action's JSON) applies them on the struck enemy for a fixed short time, the stream
facing the player.

Usage: python 08-build-soulrender-soultrap.py [--modlist E:\\Zenderal]
"""
import argparse
import importlib.util
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'Prophecy', 'tools'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'StingAndRise', 'tools'))
import _bsa                                                      # noqa: E402
import nifse                                                     # noqa: E402

_spec = importlib.util.spec_from_file_location('rb', os.path.join(HERE, '03-build-rage-blood.py'))
rb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rb)

BS = chr(92)
MESHES = {  # BSA path -> our file name
    BS.join(['meshes', 'magic', 'soultraptargeteffects.nif']): 'SoulrenderSoul.nif',
    BS.join(['meshes', 'magic', 'soultraptargetpointfx.nif']): 'SoulrenderStream.nif',
}
OUT_REL = os.path.join('meshes', 'Zenderal', 'Rage')
OPACITY = 0.5
# the DISPLAYED dark red along the palette's U (base scales are 1 and 6 in these meshes: the ramp is written as is and
# the 6x shape's base scale is set to 1)
RED_RAMP = ((0.00, (0.03, 0.000, 0.000)), (0.40, (0.18, 0.010, 0.008)), (0.75, (0.40, 0.030, 0.020)), (1.00, (0.55, 0.060, 0.040)))
PALETTES = {  # the vanilla palette (lower case, as the meshes name it) -> our file
    'gradviobright.dds': 'gradsoulred.dds',
    'gradsoultrap01.dds': 'gradsoulred02.dds',
}


def red_palette(src_rgba):
    h, w = src_rgba.shape[:2]
    out = rb.ramp_palette(RED_RAMP, 1.0, np.round(src_rgba[..., 3].astype(np.float32) * OPACITY).astype(np.uint8))
    return out


def recolour(n, log):
    done = 0
    for k in range(len(n.blocks)):
        if n.btype(k) != 'BSEffectShaderProperty':
            continue
        s = n.blocks[k]
        f = rb.effect_shader(s)
        f1 = struct.unpack_from('<I', s, f['flags1'])[0]
        grey = f['grey'].decode('latin1')
        name = grey.split(BS)[-1].lower()
        assert name in PALETTES, f'unexpected palette {grey}'
        base = list(struct.unpack_from('<4f', s, f['base']))
        if not (f1 & rb.F1_PAL_ALPHA):
            base[3] *= OPACITY
        struct.pack_into('<4f', s, f['base'], *base)
        struct.pack_into('<f', s, f['base'] + 16, 1.0)                    # base colour scale: the ramp is the displayed colour
        s = rb.set_string(s, f['grey_at'], rb.T('zenderal', 'rage', PALETTES[name]))
        n.blocks[k] = s
        done += 1
        log.append(f'  shader {k}: {name} -> {PALETTES[name]}, base alpha {base[3]:.2f}' + ('' if f1 & rb.F1_PAL_ALPHA else ' (x0.5)'))
    return done


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--modlist', default=r'E:\Zenderal')
    a = ap.parse_args()
    for vanilla, ours in PALETTES.items():
        src = rb.decode_dds(rb.winning_file(a.modlist, rb.T('effects', 'gradients', vanilla)))
        rb.write_texture(a.modlist, ours[:-4], red_palette(src))
        print(f'palette {ours} ({src.shape[1]}x{src.shape[0]}, dark red, alpha x{OPACITY})')
    d, l = _bsa.listing(os.path.join(a.modlist, 'Stock Game', 'Data', 'Skyrim - Meshes1.bsa'))
    for src, out in MESHES.items():
        data = _bsa.read(d, l[src])
        n = nifse.Nif(data)
        assert n.tobytes() == data, src
        log = [out]
        done = recolour(n, log)
        assert done >= 1, log
        built = n.tobytes()
        assert nifse.Nif(built).tobytes() == built
        for mod in (rb.rr.OUT_MOD, rb.PC_MOD):
            dst = os.path.join(a.modlist, 'mods', mod, OUT_REL, out)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, 'wb').write(built)
            assert open(dst, 'rb').read() == built
        print(chr(10).join(log))
        print(f'  -> {OUT_REL}{os.sep}{out} ({done} shaders), both mods')


if __name__ == '__main__':
    main()
