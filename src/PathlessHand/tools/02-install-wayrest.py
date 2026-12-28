"""Install the Wayrest Sellsword Set (Nexus SSE 103601, by Pulcharm; asset use allowed with credit) as an MO2 mod
whose files are LOOSE: its two BSAs only load while its own WayrestSellswordSet.esl is active, and that plugin stays
unticked (Skyrim stats and forge recipes). Ostric Dal'Penn's outfit is our own records on these files, unchanged.

    python 02-install-wayrest.py <extracted archive dir> [<mods dir>]

The archive dir is the downloaded .rar extracted as is (WayrestSellswordSet.bsa, "... - Textures.bsa", .esl, the
loose meshes/*.xml). Writes <mods dir>/Wayrest Sellsword Set/ with every BSA file loose + the .esl (kept for
reference, unticked) + meta.ini pointing Wabbajack at the download. Refuses to overwrite an existing folder.
"""
import os
import shutil
import struct
import sys

import lz4.frame

MOD = 'Wayrest Sellsword Set'
DOWNLOAD = 'Wayrest Sellsword Set ESL-103601-1-1-1699743583.rar'
META = ('[General]\r\ngameName=SkyrimSE\r\nmodid=103601\r\nversion=1.1.0.0\r\nnewestVersion=\r\ncategory=""\r\n'
        f'installationFile={DOWNLOAD}\r\nrepository=Nexus\r\n')


def bsa_files(path):
    """Every (relative path, bytes) in an SSE BSA (version 105)."""
    with open(path, 'rb') as fh:
        d = fh.read()
    magic, ver, fro, aflags, fcount, filecount, tfnl, tfil, ff = struct.unpack_from('<4sIIIIIIII', d, 0)
    assert magic == b'BSA\x00' and ver == 105, (path, magic, ver)
    p = fro
    counts = []
    for _ in range(fcount):
        counts.append(struct.unpack_from('<QIIQ', d, p)[1])
        p += 24
    recs = []
    for c in counts:
        ln = d[p]
        folder = d[p + 1:p + ln].rstrip(b'\0').decode('latin1')
        p += 1 + ln
        for _ in range(c):
            _h, size, off = struct.unpack_from('<QII', d, p)
            p += 16
            recs.append((folder, size, off))
    names = d[p:p + tfil].split(b'\0')
    assert len(names) >= len(recs), (path, len(names), len(recs))
    for (folder, size, off), n in zip(recs, names):
        rel = folder + '\\' + n.decode('latin1')
        comp = bool(aflags & 4) ^ bool(size & 0x40000000)
        size &= 0x3FFFFFFF
        q = off
        if aflags & 0x100:                       # embedded file names
            ln = d[q]
            q += 1 + ln
            size -= 1 + ln
        blob = d[q:q + size]
        if comp:
            data = lz4.frame.decompress(blob[4:])
            assert len(data) == struct.unpack_from('<I', blob, 0)[0], rel
        else:
            data = blob
        yield rel, data
    assert len(recs) == filecount, (path, len(recs), filecount)


def main():
    src = sys.argv[1]
    mods = sys.argv[2] if len(sys.argv) > 2 else 'E:/Zenderal/mods'
    dest = os.path.join(mods, MOD)
    if os.path.exists(dest) and os.listdir(dest) != []:
        existing = set(os.listdir(dest))
        assert existing <= {'meshes', 'meta.ini', 'WayrestSellswordSet.esl'}, ('refusing to overwrite', dest, existing)
    n = 0
    for bsa in ('WayrestSellswordSet.bsa', 'WayrestSellswordSet - Textures.bsa'):
        for rel, data in bsa_files(os.path.join(src, bsa)):
            out = os.path.join(dest, *rel.split('\\'))
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, 'wb') as fh:
                fh.write(data)
            n += 1
    for root, _dirs, files in os.walk(os.path.join(src, 'meshes')):
        for f in files:
            rel = os.path.relpath(os.path.join(root, f), src)
            out = os.path.join(dest, rel)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            shutil.copy2(os.path.join(root, f), out)
            n += 1
    shutil.copy2(os.path.join(src, 'WayrestSellswordSet.esl'), dest)
    with open(os.path.join(dest, 'meta.ini'), 'w', encoding='utf-8', newline='') as fh:
        fh.write(META)
    print(f'{dest}: {n} files loose + the .esl (leave it unticked) + meta.ini')


if __name__ == '__main__':
    main()
