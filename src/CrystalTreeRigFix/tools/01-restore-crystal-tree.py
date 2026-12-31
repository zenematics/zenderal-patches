"""Put Enderal 2.1's own Arcane Tree mesh back over Fixed Mesh Lighting's 2.0 copy.

`_00E_ArcaneTree04 0B35D8` (model `CrystalTree03.nif`) showed its trunk torn into flat slabs at the
forks (curator's screenshots, 2026-12-09). Fixed Mesh Lighting ships Enderal **2.0's** mesh with
only its emissive fix applied (Emissive Multiple 0.25 -> 0). Enderal 2.1 re-rigged the tree: the
2.0 rig weights the trunk onto four branch bones (`Bone002`-`Bone008`), all hung at the same point
and all moved by the wind (BSTreeNode's second bone list), so the wind pulls one trunk four ways;
2.1 weights it onto two and lets the wind move only those two. 2.1 also carries FML's emissive fix
itself (Emissive Multiple 0 on every shader), so SureAI's 2.1 file, byte for byte, is FML's fix plus
the rig fix. ETATU - Bark Upscaled 2x ships the same 2.0 mesh (with its own normal maps) and already
loses to FML, so nothing of it is lost.

Asserts all of that, then writes the 2.1 file into its own MO2 mod, which must outrank
`Enderal - Fixed Mesh Lighting` (Patch Collection ranks below it).

Usage:  python 01-restore-crystal-tree.py [--check]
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
# Enderal 2.0's archives, kept from the 1.7.104 migration; only used to assert FML's copy is 2.0's.
DATA_20 = 'E:/Zenderal-backups/2026-10-19-pre-AE-migration/Stock game/Data/'
PROFILES = ['Ultra', 'Ultra - Co-op (testing)']
DEST_MOD = 'Zenderal - Crystal Tree Rig Fix'
FML = 'Enderal - Fixed Mesh Lighting'
REL = 'meshes/enderal/landscape/trees/nico/crystal trees/crystaltree03.nif'
NAME = 'crystaltree03.nif'


def winner(profile, rel):
    for line in open(f'{Z}/profiles/{profile}/modlist.txt', encoding='utf-8'):
        if line.startswith('+'):
            m = line[1:].strip()
            if os.path.isfile(f'{Z}/mods/{m}/{rel}'):
                return m
    return None


def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()


def shaders(n):
    return [k for k in range(len(n.blocks)) if n.btype(k) == 'BSLightingShaderProperty']


def emissive_mults(n):
    return [struct.unpack_from('<f', n.blocks[k], 56)[0] for k in shaders(n)]


def tree_bones(n):
    """BSTreeNode's two bone lists: (bones1, bones2) as block indices (they close the block)."""
    b = n.blocks[0]
    assert n.btype(0) == 'BSTreeNode', n.btype(0)
    # ... | numBones1 | bones1 | numBones2 | bones2  -- read from the end backwards
    for n2 in range(0, 16):
        o2 = len(b) - 4 * n2 - 4
        if struct.unpack_from('<I', b, o2)[0] != n2:
            continue
        for n1 in range(0, 16):
            o1 = o2 - 4 * n1 - 4
            if o1 > 0 and struct.unpack_from('<I', b, o1)[0] == n1:
                return (list(struct.unpack_from('<%di' % n1, b, o1 + 4)),
                        list(struct.unpack_from('<%di' % n2, b, o2 + 4)))
    raise AssertionError('BSTreeNode bone lists not found')


def extract(path, outdir):
    os.makedirs(outdir)
    got = bsa.extract(path, r'(?i)^meshes.enderal.landscape.trees.nico.crystal trees.crystaltree03\.nif$', outdir)
    return os.path.join(outdir, NAME) if got else None


def main():
    check = '--check' in sys.argv
    tmp = tempfile.mkdtemp()
    v21 = extract(DATA + 'E - Meshes.bsa', os.path.join(tmp, 'E'))
    assert v21, 'E - Meshes.bsa has no crystaltree03'
    assert not extract(DATA + 'E - Update.bsa', os.path.join(tmp, 'U')), 'E - Update ships one: use it'
    fml = f'{Z}/mods/{FML}/{REL}'
    new = Nif(open(v21, 'rb').read())
    if os.path.isfile(fml):
        old = Nif(open(fml, 'rb').read())
        # 2.1 already has FML's fix: every lighting shader's Emissive Multiple is 0 in both.
        assert all(m == 0 for m in emissive_mults(new)), emissive_mults(new)
        assert all(m == 0 for m in emissive_mults(old)), emissive_mults(old)
        # The rig: 2.1's wind moves fewer bones than FML's (2.0's).
        b21, bf = tree_bones(new), tree_bones(old)
        assert len(b21[1]) < len(bf[1]), (b21, bf)
        print('wind bones: FML', len(bf[1]), '-> 2.1', len(b21[1]))
        if os.path.isfile(DATA_20 + 'E - Meshes.bsa'):
            v20 = extract(DATA_20 + 'E - Meshes.bsa', os.path.join(tmp, 'O'))
            o20 = Nif(open(v20, 'rb').read())
            diff = {o20.btype(k) for k in range(len(o20.blocks)) if bytes(o20.blocks[k]) != bytes(old.blocks[k])}
            assert len(o20.blocks) == len(old.blocks) and diff <= {'BSLightingShaderProperty'}, diff
            print('FML copy = Enderal 2.0 mesh + shader edits only')
    for prof in PROFILES:
        w = winner(prof, REL)
        assert w in (FML, DEST_MOD), (prof, w)
        if not check and w != DEST_MOD:
            print(f'NOTE {prof}: {DEST_MOD} must be ticked and outrank {FML}')
    out = f'{Z}/mods/{DEST_MOD}/{REL}'
    if check:
        ok = os.path.isfile(out) and md5(out) == md5(v21)
        print(('ok      ' if ok else 'MISSING ') + NAME)
        return
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(v21, 'rb') as f:
        data = f.read()
    with open(out, 'wb') as f:
        f.write(data)
    assert md5(out) == md5(v21)
    print('restored', NAME, md5(v21)[:8])


if __name__ == '__main__':
    main()
