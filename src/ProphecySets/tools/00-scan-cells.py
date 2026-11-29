"""Which active plugins touch the interior cells the Prophecy armor sets are laid out in?

Walks every enabled plugin of the live load order (profile Ultra), groups included: the CELL record itself (its
header: the last one is what our cell override must copy) and every record inside that cell's children group (refs a
plugin adds or moves). FormIDs resolve through each plugin's own MAST list (ESL-flagged plugins use the light FormID
space). Writes tools/cells.json, which 02-place-sets.py reads: the header owner of each cell and the refs it must
not ignore (added or overridden by a plugin the placement does not read).

Usage:  python src/ProphecySets/tools/00-scan-cells.py
"""
import json
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
TOOLS = json.load(open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8-sig'))
MO2 = TOOLS['modlistRoot']
PROFILE = os.path.join(MO2, 'profiles', 'Ultra')
MODS = os.path.join(MO2, 'mods')
GAME_DATA = TOOLS['gameDataDir']
OUT = os.path.join(HERE, 'cells.json')
READ = ('Skyrim.esm', 'Update.esm', 'Enderal - Forgotten Stories.esm', 'Enderal SE - Gameplay Overhaul.esp')
OURS = 'Zenderal - Prophecy Armor Sets.esp'

sys.path.insert(0, HERE)
from places import PLACES  # noqa: E402


def plugin_paths():
    mods = [l[1:].strip() for l in open(os.path.join(PROFILE, 'modlist.txt'), encoding='utf-8') if l.startswith('+')]
    loc = {}
    for f in os.listdir(GAME_DATA):
        if f.lower().endswith(('.esm', '.esp', '.esl')):
            loc[f.lower()] = os.path.join(GAME_DATA, f)
    for m in reversed(mods):           # modlist.txt is highest priority first; later assignment wins
        d = os.path.join(MODS, m)
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.lower().endswith(('.esm', '.esp', '.esl')):
                    loc[f.lower()] = os.path.join(d, f)
    order = ['Skyrim.esm', 'Update.esm', 'Enderal - Forgotten Stories.esm']
    for l in open(os.path.join(PROFILE, 'plugins.txt'), encoding='utf-8'):
        l = l.strip()
        if l.startswith('*') and l[1:] not in order:
            order.append(l[1:])
    return [(p, loc[p.lower()]) for p in order if p.lower() in loc]


def scan(path, cells):
    """{cell FormKey: dict(header=bool, refs={FormKey: 'new'|'override'})} for the cells this plugin touches."""
    data = open(path, 'rb').read()
    hdr_size = struct.unpack_from('<I', data, 4)[0]
    flags = struct.unpack_from('<I', data, 8)[0]
    masters = [m.decode('utf-8', 'replace') for m in re.findall(rb'MAST..([^\x00]*)\x00', data[24:24 + hdr_size])]
    self_name = os.path.basename(path)

    def fk(fid):
        idx = fid >> 24
        owner = masters[idx] if idx < len(masters) else self_name
        local = fid & 0xFFFFFF
        if idx >= len(masters) and flags & 0x200:
            local = fid & 0xFFF
        return '%06X:%s' % (local, owner)

    out = {}
    stack = []                         # (group end, cell FormKey or None)
    pos = 24 + hdr_size
    while pos < len(data):
        while stack and pos >= stack[-1][0]:
            stack.pop()
        typ = data[pos:pos + 4]
        size = struct.unpack_from('<I', data, pos + 4)[0]
        if typ == b'GRUP':
            label = struct.unpack_from('<I', data, pos + 8)[0]
            gtype = struct.unpack_from('<i', data, pos + 12)[0]
            cell = stack[-1][1] if stack else None
            if gtype == 6:             # cell children
                cell = fk(label)
            stack.append((pos + size, cell))
            pos += 24
            continue
        f = fk(struct.unpack_from('<I', data, pos + 12)[0])
        if typ == b'CELL' and f in cells:
            out.setdefault(f, dict(header=False, refs={}))['header'] = True
        cell = stack[-1][1] if stack else None
        if cell in cells and typ in (b'REFR', b'ACHR', b'PGRE', b'PHZD'):
            out.setdefault(cell, dict(header=False, refs={}))['refs'][f] = 'new' if f.endswith(':' + self_name) else 'override'
        pos += 24 + size
    return out


def main():
    cells = {p['cell_fk']: k for k, p in PLACES.items()}
    result = {fk: dict(set=k, headers=[], foreign={}) for fk, k in cells.items()}
    for name, path in plugin_paths():
        if name == OURS:
            continue
        for fk, hit in scan(path, set(cells)).items():
            if hit['header']:
                result[fk]['headers'].append(name)
            if name not in READ:
                for r, how in hit['refs'].items():
                    result[fk]['foreign'].setdefault(r, []).append((name, how))
    for fk, r in result.items():
        print('%-18s %-30s header %s; %d refs from plugins the placement does not read' % (
            r['set'], fk, ' > '.join(r['headers']), len(r['foreign'])))
        for ref, who in sorted(r['foreign'].items())[:12]:
            print('      %s  %s' % (ref, ', '.join('%s (%s)' % w for w in who)))
    json.dump(result, open(OUT, 'w', encoding='utf-8'), indent=1)
    print('->', OUT)


if __name__ == '__main__':
    main()
