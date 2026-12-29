"""RETIRED 2026-12-11 (curator: "just restore Starlight to its intended effects"): the copies this wrote were deleted from
Patch Collection; do not run it. Kept as the record of what the smoke is.

Supernova's explosions (Sorcery's Starlight: Falling Star = Stardust 000815, the Rupture spells, Supernova) without
their smoke clouds.
The curator (2026-12-09): "Falling star ... now drops a giant black cloud of smoke"; (2026-12-11): the Starlight lights
and heavies "create a black cloud effect which fills the screen". Nothing of ours changed the spells: Prophecy's
overrides only rename and reprice them, no Zenderal plugin touches their impact chains, and no loose file in
E:/Zenderal/mods shadows any file of Supernova.bsa (checked). The clouds are the mod's own: each Nuke*Exp.nif carries
`SmokeParticles*` systems (fxsmokepuffanim04 on the gradNuke palettes, a nuke's mushroom cloud) next to the fireball,
glow, sparks and stars. Bottled Shaders 2.0 (installed 2026-12-06) draws them far darker than before, and the pack
looked right under 1.0.x. This writes our own copies of the five meshes with every smoke system (and the burning
ground's chromatic-aberration mist) detached from its parent (the tools/03 Rage-blood pattern: the blocks stay in the
file, nothing points at them), fireball / glow / sparks / stars untouched, into Patch Collection at the meshes' own
paths. Delete the files to get the mod's meshes back.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, 'src', 'StingAndRise', 'tools'))
import _bsa                                                      # noqa: E402
import nifse                                                     # noqa: E402

BS = chr(92)
MODLIST = r'E:\Zenderal'
PACK_BSA = os.path.join(MODLIST, 'mods', 'Constellation Magic', 'Supernova.bsa')
OUT_MOD = 'Zenderal - Patch Collection'
NODE_TYPES = ('NiNode', 'BSFadeNode', 'NiBillboardNode', 'BSValueNode', 'BSOrderedNode', 'NiSwitchNode')
MESHES = ('nukesmallexpa', 'nukesmallexpb', 'nukebigexp', 'nukemegaexp', 'nukehazardmain')


def unwanted(name):
    return name.startswith('smokeparticles') or name == 'chromaticabbermistfx'


def detach(n, idx):
    hit = 0
    for k in range(len(n.blocks)):
        if n.btype(k) in NODE_TYPES:
            o, kids = nifse.node_children(n.blocks[k])
            if idx in kids:
                n.blocks[k] = nifse.set_children(n.blocks[k], [-1 if c == idx else c for c in kids])
                hit += 1
    return hit


def main():
    d, listing = _bsa.listing(PACK_BSA)
    for stem in MESHES:
        mesh = BS.join(('meshes', 'supernova', stem + '.nif'))
        key = [k for k in listing if k.lower() == mesh][0]
        src = _bsa.read(d, listing[key])
        n = nifse.Nif(src)
        assert n.tobytes() == src, 'round trip'
        names = {}
        for k in range(len(n.blocks)):
            if n.btype(k) == 'NiParticleSystem':
                names[k] = (n.string(struct.unpack_from('<i', n.blocks[k], 0)[0]) or '').lower()
        gone = []
        for k, name in names.items():
            if unwanted(name):
                assert detach(n, k) == 1, name
                gone.append(name)
        assert gone, stem
        kept = [nm for k, nm in names.items() if not unwanted(nm)]
        out = os.path.join(MODLIST, 'mods', OUT_MOD, mesh)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'wb') as f:
            f.write(n.tobytes())
        print(f'{stem}: detached {len(gone)} ({", ".join(sorted(set(gone)))}), kept {kept}')

if __name__ == '__main__':
    main()
