"""Zen's own facegen: the face donor's winning head mesh and face tint, copied to Zen's name (zen.py FACE_DONOR).

Zen carries the donor's face data on his own record (no Traits template, so he keeps his own voice type), and an
NPC's look lives in its facegen head mesh, not its record. The engine finds the mesh by the NPC's own plugin and
FormID, and builds the tint path itself (SkyrimSE.exe 1.7.104 +0x3BFC70; FormID & 0xFFF for a light plugin): with no
tint file there the renderer crashes on load (the Pathless Hand's Ostric, 2026-11-21). So BOTH files are written,
the tint first, and the mesh's tint slot (texture set slot 6) names Zen's tint as the Creation Kit writes it:

    facegeom\\skyrim.esm\\000966b6.nif -> facegeom\\Zenderal - Necromancers.esp\\00000E10.nif
    facetint\\skyrim.esm\\000966b6.dds -> facetint\\Zenderal - Necromancers.esp\\00000E10.dds

The eyes' diffuse becomes EYES, vanilla's red vampire eyes (Skyrim - Textures0.bsa).

His Echoes (0xE11) take Zen as their Traits template, so the engine shows them Zen's files: they need none of their
own. Not committed (copies of SureAI's / a face mod's files); rerun after a mod that ships the donor's face changes,
or when the curator's own face for Zen arrives (then this tool takes that head mesh instead).

    python src/Necromancers/tools/06-zen-face.py [--target <MO2 mod folder>]
"""
import argparse
import importlib.util
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'src', 'StingAndRise', 'tools'))
import nifse  # noqa: E402

_spec = importlib.util.spec_from_file_location('_bsa', os.path.join(ROOT, 'src', 'Prophecy', 'tools', '_bsa.py'))
_bsa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_bsa)

TOOLS = json.load(open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))
MODLIST = TOOLS['modlistRoot']
DATA = TOOLS['gameDataDir']
PROFILE = 'Ultra'
PLUGIN = 'Zenderal - Necromancers.esp'
ZEN = 0xE10                     # zen.ID_ZEN
DONOR = 0x0966B6                # zen.FACE_DONOR_ID (_00E_Silberhain_GuardDummy, Skyrim.esm)
EYES = r'textures\actors\character\eyes\eyevampire_01.dds'    # red eyes (curator's reference, 2026-12-04)
GEOM = os.path.join('meshes', 'actors', 'character', 'facegendata', 'facegeom')
TINT = os.path.join('textures', 'actors', 'character', 'facegendata', 'facetint')
MESH_BSAS = ('E - Update.bsa', 'E - Meshes.bsa', 'Skyrim - Meshes1.bsa', 'Skyrim - Meshes0.bsa')   # last loaded first
TEX_BSAS = ('E - Update.bsa', 'E - Textures2.bsa', 'E - Textures1.bsa') + tuple(
    'Skyrim - Textures%d.bsa' % i for i in range(8, -1, -1))


def enabled_mods():
    """Enabled mods, highest priority first (MO2's modlist.txt lists the winner first)."""
    path = os.path.join(MODLIST, 'profiles', PROFILE, 'modlist.txt')
    return [l.rstrip('\r\n')[1:] for l in open(path, encoding='utf-8-sig') if l.startswith('+')]


_bsa_cache = {}


def game_bytes(rel, mods, bsas):
    """(source, bytes) of the load order's copy: the highest loose file, else the last-loaded BSA that has it."""
    for m in mods:
        p = os.path.join(MODLIST, 'mods', m, rel)
        if os.path.isfile(p):
            return m, open(p, 'rb').read()
    key = rel.replace('/', '\\').lower()
    for name in bsas:
        path = os.path.join(DATA, name)
        if not os.path.isfile(path):
            continue
        if name not in _bsa_cache:
            _bsa_cache[name] = _bsa.listing(path)
        data, listing = _bsa_cache[name]
        if key in listing:
            return name, _bsa.read(data, listing[key])
    sys.exit('no source for ' + rel)


def point_tint(nif, old_end, new_rel):
    """Every texture set whose slot 6 names the donor's tint -> new_rel (the head shape's); returns how many."""
    n = 0
    for k in nif.find('BSShaderTextureSet'):
        paths = nifse.texture_paths(nif.blocks[k])
        if len(paths) == 9 and paths[6].lower().replace('/', '\\').endswith(old_end):
            paths[6] = new_rel
            nif.blocks[k] = nifse.texture_set(paths)
            assert nifse.texture_paths(nif.blocks[k])[6] == new_rel
            n += 1
    return n


def point_eyes(nif, new_rel):
    """The eyes' texture set (slot 0 in an eyes folder) -> new_rel as its diffuse; returns how many."""
    n = 0
    for k in nif.find('BSShaderTextureSet'):
        paths = nifse.texture_paths(nif.blocks[k])
        if paths and '\\eyes\\' in paths[0].lower().replace('/', '\\'):
            print('eyes: %s -> %s' % (paths[0], new_rel))
            paths[0] = new_rel
            nif.blocks[k] = nifse.texture_set(paths)
            assert nifse.texture_paths(nif.blocks[k])[0] == new_rel
            n += 1
    return n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--target', default=os.path.join(MODLIST, 'mods', 'Zenderal - Necromancers'))
    args = ap.parse_args()
    assert os.path.isfile(os.path.join(args.target, PLUGIN)), 'no %s in %s' % (PLUGIN, args.target)
    mods = enabled_mods()

    mesh_rel = os.path.join(GEOM, 'skyrim.esm', '%08x.nif' % DONOR)
    tint_rel = os.path.join(TINT, 'skyrim.esm', '%08x.dds' % DONOR)
    msrc, raw = game_bytes(mesh_rel, mods, MESH_BSAS)
    tsrc, tint_raw = game_bytes(tint_rel, mods, TEX_BSAS)
    assert tint_raw[:4] == b'DDS ', tint_rel
    print('donor head mesh: %s (%s, %d bytes)' % (mesh_rel, msrc, len(raw)))
    print('donor face tint: %s (%s, %d bytes)' % (tint_rel, tsrc, len(tint_raw)))

    nif = nifse.Nif(raw)
    assert nif.tobytes() == raw, 'nifse does not round-trip the donor mesh'
    new_tint = os.path.join(TINT, PLUGIN, '%08X.dds' % ZEN)
    n = point_tint(nif, r'facetint\skyrim.esm\%08x.dds' % DONOR, new_tint.replace('/', '\\'))
    assert n == 1, 'tint slot named in %d texture sets' % n
    esrc, _ = game_bytes(EYES, mods, TEX_BSAS)              # exits if the load order lacks it
    print('eye texture: %s (%s)' % (EYES, esrc))
    assert point_eyes(nif, EYES) == 1, 'eye texture sets'
    shapes = [nif.string(struct.unpack_from('<i', nif.blocks[k], 0)[0]) for k in range(len(nif.blocks))
              if nif.btype(k) in ('BSDynamicTriShape', 'BSTriShape')]
    print('mesh shapes: %s' % ', '.join(shapes))
    out = nif.tobytes()
    assert nifse.Nif(out).tobytes() == out

    tint_dst = os.path.join(args.target, new_tint)
    mesh_dst = os.path.join(args.target, GEOM, PLUGIN, '%08X.nif' % ZEN)
    os.makedirs(os.path.dirname(tint_dst), exist_ok=True)
    os.makedirs(os.path.dirname(mesh_dst), exist_ok=True)
    open(tint_dst, 'wb').write(tint_raw)          # first: a mesh without its tint crashes the game
    open(mesh_dst, 'wb').write(out)
    print('wrote %s\nwrote %s' % (tint_dst, mesh_dst))


if __name__ == '__main__':
    main()
