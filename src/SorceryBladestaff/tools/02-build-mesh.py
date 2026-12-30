"""DIAGNOSTIC ONLY, NEVER SHIPPED (curator 2026-12-10: no copy of Pretty's mesh). The Arcane Bladestaff's meshes: Pretty Enderal Armory's Staff of Ice Spikes (Praedyth's 'alteration' concept staff, the
curator's pick 2026-12-10) copied with ONE change: the root's `Prn` string `WeaponStaff` -> `WeaponBack`. The staff is a
warhammer-type WEAP (the moveset's animation type); with `Prn` naming the staff node the engine kept it on the back
while the player swung empty hands (curator, first test). Only the header string table changes (SSE nifs keep every
string there); the 1st-person mesh is copied unchanged.

Writes meshes/Zenderal/Prophecy/ArcaneBladestaff.nif + ArcaneBladestaff1st.nif into dist/Prophecy and into the live
Patch Collection. Credit Praedyth (concept staves) + Pretty Enderal Armory. Usage: python -I src/SorceryBladestaff/tools/02-build-mesh.py
"""
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
TOOLS = json.load(open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))
MODS = os.path.join(TOOLS['modlistRoot'], 'mods')
SRC = os.path.join(MODS, 'Pretty Enderal Armory', 'meshes', 'enderal', 'weapons', 'staves')
OUT_REL = os.path.join('meshes', 'Zenderal', 'Prophecy')
TARGETS = [os.path.join(MODS, 'Zenderal - Patch Collection')]   # the local test copy only; delete after the test
OLD = b'\x0b\x00\x00\x00WeaponStaff'
NEW = b'\x0a\x00\x00\x00WeaponBack'


def main():
    world = open(os.path.join(SRC, 'staffoficespikes3rd.nif'), 'rb').read()
    first = open(os.path.join(SRC, 'staffoficespikes.nif'), 'rb').read()
    assert world.count(OLD) == 1, 'Prn WeaponStaff not found once in the world mesh'
    world2 = world.replace(OLD, NEW)
    assert len(world2) == len(world) - 1 and world2.count(b'WeaponBack') == 1
    for t in TARGETS:
        d = os.path.join(t, OUT_REL)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'ArcaneBladestaff.nif'), 'wb').write(world2)
        open(os.path.join(d, 'ArcaneBladestaff1st.nif'), 'wb').write(first)
        print(f'{d}: ArcaneBladestaff.nif ({len(world2)} bytes, Prn WeaponBack) + ArcaneBladestaff1st.nif')


if __name__ == '__main__':
    main()
