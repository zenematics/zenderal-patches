"""Restore Enderal's own thin waterfall meshes over Particle Patch's Skyrim-based copies.

SureAI ships its own `meshes\\effects\\fxwaterfallthin*.nif` in `E - Meshes.bsa`: Skyrim's mesh minus its
second, crossing falls sheet (`Object02`/`03`/`04`, `fallsCrossMesh01`/`04`/`06`: shape, shader, alpha and
controllers, 12 blocks). Particle Patch (busybobo, a Skyrim
mod) replaces six of them with Skyrim's mesh again, the second sheet back, and its base splash `PCloud02`
recoloured through `GradWhiteWaterSoft` (Skyrim and Enderal: `GradWaterSpec`) with the effect-lighting flags
it tunes for ENB's [PARTICLE] settings. Player report 2026-12-09: white squares in the pool under a thin
waterfall.

Copies Enderal's file byte for byte into Zenderal - Patch Collection (which outranks Particle Patch).
Asserts, per mesh: Skyrim's copy has exactly one shape Enderal's lacks and nothing else differs in the shape list (the difference this restores), and the
current winner in the Ultra profile is Particle Patch (else nothing to restore: the mesh is left out).
Meshes where Enderal's copy has the same shaders as Skyrim's (4096x256, 512x64, the skirts) stay Particle Patch's.

Run: python src/EnderalWaterfallMeshes/tools/01-restore-thin-waterfalls.py [--check]
"""
import hashlib
import os
import struct
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'SettingsApplier', 'tools', 'capture'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'StingAndRise', 'tools'))
import bsa  # noqa: E402
from nifse import Nif  # noqa: E402

Z = 'E:/Zenderal'
DATA = Z + '/Stock Game/Data/'
PROFILES = ['Ultra', 'Ultra - Co-op (testing)']
DEST_MOD = 'Zenderal - Patch Collection'
MESHES = [
    'fxwaterfallthin128x128.nif',
    'fxwaterfallthin256x128.nif',
    'fxwaterfallthin512x128.nif',
    'fxwaterfallthin2048x128.nif',
    'fxwaterfallthin2048x512.nif',
    'fxwaterfallthin3096x256.nif',
]


def names(path):
    n = Nif(open(path, 'rb').read())
    out = set()
    for k in range(len(n.blocks)):
        if n.btype(k) in ('BSTriShape', 'NiParticleSystem', 'NiNode', 'BSOrderedNode'):
            out.add(n.btype(k) + ':' + n.string(struct.unpack_from('<i', n.blocks[k], 0)[0]))
    return out


def winner(profile, rel):
    for line in open(f'{Z}/profiles/{profile}/modlist.txt', encoding='utf-8'):
        if line.startswith('+'):
            m = line[1:].strip()
            if os.path.isfile(f'{Z}/mods/{m}/{rel}'):
                return m
    return None


def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()


def main():
    check = '--check' in sys.argv
    tmp = tempfile.mkdtemp()
    pat = r'(?i)^meshes.effects.(' + '|'.join(m[:-4] for m in MESHES) + r')\.nif$'
    for b in ('Skyrim - Meshes0.bsa', 'E - Meshes.bsa'):
        os.makedirs(os.path.join(tmp, b[:1]))
        got = bsa.extract(DATA + b, pat, os.path.join(tmp, b[:1]))
        assert len(got) == len(MESHES), (b, got)
    os.makedirs(os.path.join(tmp, 'U'))
    assert not bsa.extract(DATA + 'E - Update.bsa', pat, os.path.join(tmp, 'U')), 'E - Update ships one: use it'
    dest = f'{Z}/mods/{DEST_MOD}/meshes/effects'
    os.makedirs(dest, exist_ok=True)
    for m in MESHES:
        sky, end = os.path.join(tmp, 'S', m), os.path.join(tmp, 'E', m)
        extra = names(sky) - names(end)
        assert len(extra) == 1 and not names(end) - names(sky), (m, extra)
        rel = 'meshes/effects/' + m
        for prof in PROFILES:
            w = winner(prof, rel)
            assert w in ('Particle Patch', DEST_MOD), (prof, m, w)
        out = os.path.join(dest, m)
        if check:
            ok = os.path.isfile(out) and md5(out) == md5(end)
            print(('ok      ' if ok else 'MISSING ') + m)
            continue
        with open(end, 'rb') as f:
            data = f.read()
        with open(out, 'wb') as f:
            f.write(data)
        assert md5(out) == md5(end)
        print('restored', m, md5(end)[:8])


if __name__ == '__main__':
    main()
