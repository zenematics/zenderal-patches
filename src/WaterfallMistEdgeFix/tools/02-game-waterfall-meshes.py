"""Replace Water for ENB's waterfall meshes with the game's own copies (round 2, 2026-12-11).

Round 1 (tools/01: Vertex_Alpha back on the mist cards) changed nothing in game: the mist still drew as
straight-edged sheets. So the baseline: for every meshes/effects/*.nif Water for ENB - Particle Waterfalls ships,
the game's own copy (E - Update.bsa, then E - Meshes.bsa, then Skyrim - Meshes0/1.bsa: Enderal's archive order)
goes byte for byte into Zenderal - Waterfall Mist Edge Fix, which sits at the top of MO2's priority in Ultra and so
also beats Particle Patch and PG Patcher Output for these paths. Paths only Water for ENB ships are left out (no
game record can name them: the mod has no plugin). Clears the mod's meshes/effects first.

Run: python src/WaterfallMistEdgeFix/tools/02-game-waterfall-meshes.py [--check]
"""
import hashlib
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'SettingsApplier', 'tools', 'capture'))
import bsa  # noqa: E402

Z = 'E:/Zenderal'
DATA = Z + '/Stock Game/Data/'
SOURCE = Z + '/mods/Water for ENB - Particle Waterfalls/meshes/effects'
DEST = Z + '/mods/Zenderal - Waterfall Mist Edge Fix/meshes/effects'
ARCHIVES = ['E - Update.bsa', 'E - Meshes.bsa', 'Skyrim - Meshes0.bsa', 'Skyrim - Meshes1.bsa']


def md5(b):
    return hashlib.md5(b).hexdigest()


def main():
    check = '--check' in sys.argv
    names = sorted(f.lower() for f in os.listdir(SOURCE) if f.lower().endswith('.nif'))
    pat = r'(?i)^meshes.effects.(' + '|'.join(n[:-4] for n in names) + r')\.nif$'
    tmp = tempfile.mkdtemp()
    game = {}
    for a in ARCHIVES:
        d = os.path.join(tmp, a)
        os.makedirs(d)
        if not os.path.isfile(DATA + a):
            continue
        for full in bsa.extract(DATA + a, pat, d):
            n = os.path.basename(full).lower()
            game.setdefault(n, (a, os.path.join(d, os.path.basename(full))))
    if check:
        bad = 0
        for n in names:
            if n in game:
                p = os.path.join(DEST, n)
                ok = os.path.isfile(p) and md5(open(p, 'rb').read()) == md5(open(game[n][1], 'rb').read())
                bad += not ok
                print(('ok      ' if ok else 'STALE   ') + n)
        sys.exit(1 if bad else 0)
    if os.path.isdir(DEST):
        shutil.rmtree(DEST)
    os.makedirs(DEST)
    for n in names:
        if n not in game:
            print('skip (no game copy)', n)
            continue
        a, p = game[n]
        data = open(p, 'rb').read()
        open(os.path.join(DEST, n), 'wb').write(data)
        print(f'{n:36s} {a:22s} {md5(data)[:8]}')
    print(len(os.listdir(DEST)), 'meshes')


if __name__ == '__main__':
    main()
