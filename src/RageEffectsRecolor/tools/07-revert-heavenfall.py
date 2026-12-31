r"""Heavenfall back to the pre-2026-12-08 recolour (curator, 2026-12-08 evening: "Revert Heavensfall back to how it was
before todays tinkering"), the other eight meshes as tools/01 -> 03 make them.

Runs tools/00 (the committed-before-today tools/01, verbatim) into the standalone mod, keeps Heavenfall's mesh and the
whole gradientz palette folder, runs tools/01 then tools/03 (which skips Heavenfall), and puts the kept mesh and
palettes into both mods. Also removes the fissure mesh / textures of the reverted build. Run this instead of 01 -> 03.
"""
import argparse
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
OUT_MOD, PC_MOD = 'Zenderal - Rage Effects Recolor', 'Zenderal - Patch Collection'
HEAVENFALL = 'DarkWarriorBeamSlashProj_Upgraded.nif'
FISSURE = [os.path.join('meshes', 'Zenderal', 'Rage', 'HeavenfallFissure.nif'),
           os.path.join('textures', 'zenderal', 'rage', 'fissure.dds'), os.path.join('textures', 'zenderal', 'rage', 'fissureglow.dds')]


def run(script, *args):
    r = subprocess.run([PY, os.path.join(HERE, script), *args], capture_output=True, text=True)
    sys.stdout.write(r.stdout[-1500:])
    assert r.returncode == 0, script + '\n' + r.stderr[-3000:]


def main():
    """18:00: Heavenfall is blood again (tools/03 VIA_BLOOD), so this only runs 01 -> 03 and removes the fissure files;
    tools/00 (the pre-2026-12-08 recolour) stays on disk for the record and is no longer run."""
    ap = argparse.ArgumentParser()
    ap.add_argument('--modlist', default=r'E:\Zenderal')
    a = ap.parse_args()
    mods = os.path.join(a.modlist, 'mods')
    run('01-build-rage-recolor.py', '--modlist', a.modlist)
    run('03-build-rage-blood.py', '--modlist', a.modlist)
    for mod in (OUT_MOD, PC_MOD):
        for rel in FISSURE:
            f = os.path.join(mods, mod, rel)
            if os.path.isfile(f):
                os.remove(f)
    print('01 -> 03 run; fissure files absent from both mods')


if __name__ == '__main__':
    main()
