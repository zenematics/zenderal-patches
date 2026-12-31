"""Give the list's waterfall / rapids / splash effect meshes their soft mist edges back.

Water for ENB - Particle Waterfalls (Nexus 37061) replaces Skyrim/Enderal's effect meshes and
clear the effect shader's Vertex_Alpha flag (SLSF1 bit 3, 0x8) on mist, foam and ripple cards. Those cards are
flat planes whose edge vertices carry alpha 0: the flag is what fades them out. Without it each card draws as a
hard-edged rectangle (curator 2026-12-11: rectangles of mist at the foot of many waterfalls; likely also the
'white squares in a pool under a thin waterfall' report of 2026-12-09).

For every mesh under meshes/effects whose winner in the Ultra profile is one of SOURCE_MODS: each BSTriShape
whose BSEffectShaderProperty lacks 0x8, whose vertex colours have an alpha below 255, and whose same-named shape
in the game's own copy (E - Meshes.bsa first, else Skyrim - Meshes0.bsa) has the flag gets the flag back. That
one bit is the only change (asserted: every other byte of the file is identical). Written into its own MO2 mod,
Zenderal - Waterfall Mist Edge Fix, which must sit directly above Water for ENB (higher priority) and be ticked
only where Water for ENB is: Patch Collection would also reach the co-op profile, which runs without it.

Run: python src/WaterfallMistEdgeFix/tools/01-build-mist-edge-fix.py [--check]
Rerun after a Water for ENB or Particle Patch update.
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
import nifse  # noqa: E402

Z = 'E:/Zenderal'
DATA = Z + '/Stock Game/Data/'
PROFILE = 'Ultra'                                   # the only profile with Water for ENB ticked
SOURCE_MODS = ['Water for ENB - Particle Waterfalls']
DEST_MOD = 'Zenderal - Waterfall Mist Edge Fix'     # its own MO2 mod, directly above Water for ENB
VERTEX_ALPHA = 0x8


def mods(profile):
    return [l[1:].strip() for l in open(f'{Z}/profiles/{profile}/modlist.txt', encoding='utf-8') if l.startswith('+')]


def winner(order, rel):
    for m in order:
        if os.path.isfile(f'{Z}/mods/{m}/{rel}'):
            return m
    return None


def shader_flags_at(b):
    nextra = struct.unpack_from('<I', b, 4)[0]
    return 8 + 4 * nextra + 4


def effect_shapes(n):
    """[(shape name, shader block, vertex alpha min)] for BSTriShapes with an effect shader."""
    out = []
    for k in range(len(n.blocks)):
        if n.btype(k) != 'BSTriShape':
            continue
        b = n.blocks[k]
        sh = struct.unpack_from('<i', b, nifse.av_fields(b)['end'] + 20)[0]
        if sh < 0 or n.btype(sh) != 'BSEffectShaderProperty':
            continue
        try:
            col = nifse.read_trishape(b).get('color')
        except AssertionError:
            col = None
        amin = 255 if col is None else int(col[:, 3].min())
        out.append((n.string(struct.unpack_from('<i', b, 0)[0]), sh, amin))
    return out


def flags1(n, sh):
    return struct.unpack_from('<I', n.blocks[sh], shader_flags_at(n.blocks[sh]))[0]


def main():
    check = '--check' in sys.argv
    import warnings
    warnings.filterwarnings('ignore')
    order = [m for m in mods(PROFILE) if m != DEST_MOD]
    cands = set()
    for m in SOURCE_MODS:
        root = f'{Z}/mods/{m}/meshes/effects'
        for f in os.listdir(root):
            if f.lower().endswith('.nif'):
                cands.add(f.lower())
    tmp = tempfile.mkdtemp()
    van = {}
    for b in ('E - Meshes.bsa', 'Skyrim - Meshes0.bsa'):
        d = os.path.join(tmp, b[:1])
        os.makedirs(d)
        pat = r'(?i)^meshes.effects.[^/\\]+\.nif$'
        for full in bsa.extract(DATA + b, pat, d):
            name = os.path.basename(full).lower()
            if name in cands and name not in van:
                van[name] = os.path.join(d, os.path.basename(full))
    dest = f'{Z}/mods/{DEST_MOD}/meshes/effects'
    os.makedirs(dest, exist_ok=True)
    total = files = 0
    for name in sorted(cands):
        rel = 'meshes/effects/' + name
        src_mod = winner(order, rel)
        if src_mod not in SOURCE_MODS or name not in van:
            continue
        src = f'{Z}/mods/{src_mod}/{rel}'
        data = open(src, 'rb').read()
        n = nifse.Nif(data)
        v = nifse.Nif(open(van[name], 'rb').read())
        vflags = {}
        for nm, sh, _ in effect_shapes(v):
            vflags.setdefault(nm, []).append(flags1(v, sh))
        fix = set()
        for nm, sh, amin in effect_shapes(n):
            if flags1(n, sh) & VERTEX_ALPHA or amin == 255 or nm not in vflags:
                continue
            if all(f & VERTEX_ALPHA for f in vflags[nm]):
                fix.add(sh)
                print(f'  {name:36s} {nm}')
        if not fix:
            continue
        out = bytearray(data)
        before = n.tobytes()
        assert before == data, ('round trip', name)
        for sh in fix:
            o = shader_flags_at(n.blocks[sh])
            n.blocks[sh][o] |= VERTEX_ALPHA
        after = n.tobytes()
        diff = [i for i in range(len(data)) if data[i] != after[i]]
        assert len(after) == len(data) and len(diff) == len(fix), (name, len(diff), len(fix))
        files += 1
        total += len(fix)
        target = os.path.join(dest, name)
        if check:
            ok = os.path.isfile(target) and open(target, 'rb').read() == after
            print(('ok      ' if ok else 'STALE   ') + name)
            continue
        with open(target, 'wb') as f:
            f.write(after)
        print('wrote', name, 'from', src_mod, hashlib.md5(after).hexdigest()[:8])
    print(f'{files} meshes, {total} shaders given vertex alpha back')
    assert files, 'nothing to fix: has the source mod changed?'


if __name__ == '__main__':
    main()
