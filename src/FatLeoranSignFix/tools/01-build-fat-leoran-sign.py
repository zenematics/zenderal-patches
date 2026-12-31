r"""Generate the Fat Leoran Sign Fix plugin YAML and its mesh -- never hand-edit FatLeoranSignFixESP/.

Curator (2026-12-27): the tavern in Ark's Nobles' Quarter hangs a sign for "The Bee and Barb", Skyrim's Riften inn.
SureAI's sign (MSTT 152935) is Skyrim's Bee and Barb mesh with a texture swap: part 0, "SignBanneredMare:8" (the painted
board), gets TXST 152934 (fatleoransign.dds). The engine goes by the part's number. SMIM's mesh lists its parts frame,
board, metal, so part 0 is the wooden frame: the frame got the artwork and the board kept Skyrim's. PG Patcher copied the
mesh and renumbered the swap for its own order, still onto the frame (PG_1.esp, index 2).

Fix: 152935 on its own copy of SMIM's mesh (byte for byte; SMIM's author allows its assets in any mod), with the swap on
the board's number in that file, to our own TXST 0x800: SureAI's diffuse out of E - Textures2.bsa and ETATU's normal map.
Not SureAI's TXST 152934: ETATU's 4K fatleoransign.dds wins its path and paints the wooden frame as pale bare metal for a
Complex Material shader (its own mesh has one, SMIM's does not), so the frame would have come out bleached. The copy's folder is in PG Patcher's blocklist (*\zenderal\signs\*): PG Patcher reorders
parts, and this plugin would then name the wrong one again. Load after PG_1.esp.

The plain Bee and Barb sign (0EA62B) at Riverville's Honey Farm is SureAI's own choice and stays.

Usage: python 01-build-fat-leoran-sign.py [<MO2 mod folder to write the mesh into>]
"""
import json
import os
import re
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'src', 'StingAndRise', 'tools'))
import nifse  # noqa: E402

MODS = json.load(open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8'))['modsDir']
SMIM = os.path.join(MODS, 'Static Mesh Improvement Mod', 'meshes', 'clutter', 'signage', 'riften',
                    'signrtbeeandbarb01.nif')
RECORD = '_00E_CapitalCity_Sign_FatLeoranInn - 152935_Skyrim.esm.yaml'
BASE = os.path.join(ROOT, 'reference', 'base-2.1.4.4', 'Skyrim', 'MoveableStatics', RECORD)
PLUGIN = 'Zenderal - Fat Leoran Sign Fix.esp'
OUT = os.path.join(ROOT, 'src', 'FatLeoranSignFix', 'FatLeoranSignFixESP')
MESH = 'Zenderal\\Signs\\FatLeoranSign.nif'
BOARD, BOARD_TEX = 'SignBanneredMare:8', 'signrtbeeandbarb01.dds'
SWAP = '152934:Skyrim.esm'                      # _00E_CapitalCity_FatLeoranInn_Sign, SureAI's texture set
NEW, NEW_EDID = '000800:' + PLUGIN, 'ZEN_FatLeoranSign'
DIFFUSE = 'Zenderal\\Signs\\fatleoransign.dds'     # SureAI's, under a path no texture mod replaces
NORMAL = 'enderal\\architecture\\Ark\\fatleoransign_n.dds'     # ETATU's relief of the same artwork
BSA, BSA_TEX = 'E - Textures2.bsa', ('textures\\enderal\\architecture\\ark', 'fatleoransign.dds')


def parts(nif):
    """(shape name, diffuse) of the mesh's shapes in scene order: what a texture swap's index counts."""
    out = []

    def refs(b, kind, lo, hi):
        for o in range(lo, min(len(b) - 3, hi), 4):
            r = struct.unpack_from('<i', b, o)[0]
            if 0 <= r < len(nif.blocks) and nif.btype(r) == kind:
                return r
        return None

    def walk(i):
        t, b = nif.btype(i), nif.blocks[i]
        if t == 'BSTriShape':
            sh = refs(b, 'BSLightingShaderProperty', 40, 140)
            ts = refs(nif.blocks[sh], 'BSShaderTextureSet', 16, 60)
            out.append((nif.string(struct.unpack_from('<I', b, 0)[0]), nifse.texture_paths(nif.blocks[ts])[0].lower()))
        elif t in ('NiNode', 'BSFadeNode'):
            for c in nifse.node_children(b)[1]:
                if c >= 0:
                    walk(c)
    walk(0)
    return out


def from_bsa(path, folder, name):
    """One file out of an SSE archive (v105)."""
    import lz4.frame
    with open(path, 'rb') as f:
        ver, off, flags, nfold, nfile, _, namelen = struct.unpack('<4x7I', f.read(32))
        assert ver == 105, ver
        f.seek(off)
        counts = [struct.unpack('<QIIQ', f.read(24))[1] for _ in range(nfold)]
        files = []
        for c in counts:
            d = f.read(f.read(1)[0])[:-1].decode('latin-1').lower()
            files += [(d,) + struct.unpack('<QII', f.read(16))[1:] for _ in range(c)]
        names = f.read(namelen).split(b'\0')
        hit = [(s, o) for (d, s, o), n in zip(files, names) if d == folder and n.decode('latin-1').lower() == name]
        assert len(hit) == 1, (path, folder, name, len(hit))
        size, at = hit[0]
        f.seek(at)
        raw = f.read(size & 0x3FFFFFFF)
    if flags & 0x100:
        raw = raw[1 + raw[0]:]
    return lz4.frame.decompress(raw[4:]) if bool(flags & 4) != bool(size & 0x40000000) else raw


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text.replace('\r\n', '\n').replace('\n', '\r\n'))


def main():
    data = open(SMIM, 'rb').read()
    ps = parts(nifse.Nif(data))
    hits = [i for i, (n, tex) in enumerate(ps) if n == BOARD]
    assert len(hits) == 1 and ps[hits[0]][1].endswith(BOARD_TEX), ps
    board = hits[0]
    assert [i for i, (_, tex) in enumerate(ps) if tex.endswith(BOARD_TEX)] == [board], ps     # nothing else shows it

    src = open(BASE, encoding='utf-8').read().replace('\r\n', '\n')
    new, a = re.subn(r'^  File: Clutter\\Signage\\Riften\\SignRTBeeandBarb01\.nif$', lambda _: '  File: ' + MESH, src,
                     flags=re.M)
    new, b = re.subn(r'^  Data: 0x[0-9A-F]+\n', '', new, flags=re.M)      # the old mesh's texture hashes
    new, c = re.subn(rf'^  - Name: {BOARD}\n    NewTexture: {re.escape(SWAP)}\n',
                     f'  - Name: {BOARD}\n    NewTexture: {NEW}\n' + (f'    Index: {board}\n' if board else ''), new,
                     flags=re.M)
    assert (a, b, c) == (1, 1, 1) and new.count('NewTexture') == 1, (a, b, c)

    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    write(os.path.join(OUT, 'RecordData.yaml'), '\n'.join([
        'SpriggitSource:', '  PackageName: Spriggit.Yaml.Skyrim', '  Version: 0.40', 'ModKey: ' + PLUGIN,
        'GameRelease: EnderalSE', 'ModHeader:', '  Flags:', '  - Small', '  Stats:', '    Version: 1.7',
        '  Author: Zenderal',
        "  Description: The Fat Leoran's sign in Ark shows its own artwork again, not Skyrim's Bee and Barb.",
        '  MasterReferences:', '  - Master: Skyrim.esm', '    FileSize: 0', '  - Master: Update.esm', '    FileSize: 0',
        '  - Master: Enderal - Forgotten Stories.esm', '    FileSize: 0', '  INTV: 1', '']))
    write(os.path.join(OUT, 'spriggit-meta.json'), json.dumps(
        {'PackageName': 'Spriggit.Yaml.Skyrim', 'Version': '0.40.0', 'Release': 'EnderalSE', 'ModKey': PLUGIN}, indent=2))
    write(os.path.join(OUT, 'MoveableStatics', RECORD), new)
    write(os.path.join(OUT, 'TextureSets', f'{NEW_EDID} - 000800_{PLUGIN}.yaml'), '\n'.join([
        f'FormKey: {NEW}', f'EditorID: {NEW_EDID}', f'Diffuse: {DIFFUSE}', f'NormalOrGloss: {NORMAL}', '']))
    relief = [m for m in os.listdir(MODS) if os.path.exists(os.path.join(MODS, m, 'textures', *NORMAL.split('\\')))]
    assert relief, 'no mod ships the normal map'
    print('normal map from', relief)
    print('parts of the mesh:', ps)
    print(f'swap on part {board} ({BOARD}); wrote {OUT}')

    if len(sys.argv) > 1:
        dest = os.path.join(sys.argv[1], 'meshes', *MESH.split('\\'))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, 'wb') as f:
            f.write(data)
        print('mesh ->', dest, len(data))
        tools = json.load(open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8'))
        art = from_bsa(os.path.join(tools['gameDataDir'], BSA), *BSA_TEX)
        assert art[:4] == b'DDS '
        dest = os.path.join(sys.argv[1], 'textures', *DIFFUSE.split('\\'))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, 'wb') as f:
            f.write(art)
        print('artwork ->', dest, len(art))


if __name__ == '__main__':
    main()
