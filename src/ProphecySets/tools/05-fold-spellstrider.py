"""Spellstrider Armor's files for Patch Collection (the Starseer Ranger's look, 2026-12-06).

Spellstrider Armor is a friend's unreleased mod (curator: used with their OK), on no mod site, so Wabbajack cannot
fetch it: the curator chose to ship the files the set uses inside Patch Collection. This lists them from the set's
own records (every model an ARMO/ARMA names, both weight halves of a worn model, the SMP XMLs those models name and
every texture they name that the mod ships) and, with --copy, copies them from the standalone MO2 mod folder
`Spellstrider Armor` into Patch Collection byte for byte (md5-checked). The mod's Khajiit/Argonian meshes, its plugin
and meta.ini are not used. Run 01-build-sets.py first if the set's records changed.

Usage:  python 05-fold-spellstrider.py [--copy]
"""
import glob
import hashlib
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tinker  # noqa: E402

B = chr(92)
ESP = os.path.join(HERE, '..', 'ProphecySetsESP')
SRC = os.path.join(tinker.MODS, 'Spellstrider Armor')
DST = os.path.join(tinker.MODS, 'Zenderal - Patch Collection')
SEP = re.escape(B) + '/'
TEX = re.compile(('(?i)[a-z0-9_]+[' + SEP + '][a-z0-9_ ' + SEP + '.-]*?[.]dds').encode())
XML = re.compile(('(?i)meshes[' + SEP + '][a-z0-9_ ' + SEP + '.-]*?[.]xml').encode())


def md5(p):
    m = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''):
            m.update(b)
    return m.hexdigest()


def used_files():
    models = set()
    for f in glob.glob(os.path.join(ESP, 'Arm*', 'ZPS_StarseerRanger_*.yaml')):
        for m in re.finditer(r'File: (.+?)\s*$', open(f, encoding='utf-8').read(), re.M):
            p = m.group(1).replace('/', B)
            assert p.lower().startswith('spellstrider' + B), (f, p)
            models.add('meshes' + B + p)
    assert models, 'no Starseer Ranger records'
    worn = set()
    for p in models:
        m = re.match(r'(?i)(.*_)[01]\.nif$', p)
        worn.update([m.group(1) + w + '.nif' for w in '01'] if m else [p])
    real = {}
    for dp, _, fn in os.walk(SRC):
        for f in fn:
            r = os.path.relpath(os.path.join(dp, f), SRC)
            real[r.lower()] = r
    files = set()
    for p in sorted(worn):
        assert p.lower() in real, ('missing in the mod', p)
        files.add(p.lower())
        d = open(os.path.join(SRC, real[p.lower()]), 'rb').read()
        for m in XML.finditer(d):
            x = m.group(0).decode('latin1').replace('/', B).lower()
            assert x in real, ('missing SMP file', x)
            files.add(x)
        for m in TEX.finditer(d):
            t = m.group(0).decode('latin1').replace('/', B).lower()
            q = t[t.index('textures' + B):] if ('textures' + B) in t else 'textures' + B + t
            if q in real:
                files.add(q)              # others are the game's own (cubemaps, skin) or never read (hood env mask)
    return sorted(real[f] for f in files)


def main():
    files = used_files()
    size = sum(os.path.getsize(os.path.join(SRC, f)) for f in files)
    print(f'{len(files)} files, {size / 2**20:.0f} MB')
    if '--copy' not in sys.argv:
        print('\n'.join(files))
        return
    for f in files:
        s, d = os.path.join(SRC, f), os.path.join(DST, f)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        if os.path.isfile(d) and md5(d) == md5(s):
            continue
        shutil.copy2(s, d)
        assert md5(s) == md5(d), f
    print('copied into', DST)


if __name__ == '__main__':
    sys.exit(main())
