"""Which active plugins define or override the boss NPCs the Prophecy armor sets drop from (tools/bosses.py)?

Master-aware record scan of the live load order (profile Ultra), nested groups included, FormIDs resolved through
each plugin's own MAST list (ESL-flagged plugins use the light FormID space); our own plugin is left out. Writes
tools/bosses.json ({NPC FormKey: [plugins, load order]}), which 02-boss-loot.py reads: it copies each boss's winning
record, and refuses one whose winner is a plugin it does not read.

Usage:  python src/ProphecySets/tools/00-scan-bosses.py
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
OUT = os.path.join(HERE, 'bosses.json')
OURS = 'Zenderal - Prophecy Armor Sets.esp'

sys.path.insert(0, HERE)
from bosses import BOSSES  # noqa: E402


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
    return [(p, loc[p.lower()]) for p in order if p.lower() in loc and p != OURS]


def scan(path, want):
    data = open(path, 'rb').read()
    hdr_size = struct.unpack_from('<I', data, 4)[0]
    flags = struct.unpack_from('<I', data, 8)[0]
    masters = [m.decode('utf-8', 'replace') for m in re.findall(rb'MAST..([^\x00]*)\x00', data[24:24 + hdr_size])]
    self_name = os.path.basename(path)
    hits = set()
    pos = 24 + hdr_size
    while pos < len(data):
        typ = data[pos:pos + 4]
        size = struct.unpack_from('<I', data, pos + 4)[0]
        if typ == b'GRUP':
            pos += 24
            continue
        fid = struct.unpack_from('<I', data, pos + 12)[0]
        idx = fid >> 24
        owner = masters[idx] if idx < len(masters) else self_name
        local = fid & 0xFFFFFF
        if idx >= len(masters) and flags & 0x200:
            local = fid & 0xFFF
        fk = '%06X:%s' % (local, owner)
        if fk in want:
            hits.add(fk)
        pos += 24 + size
    return hits


def main():
    want = {b['npc']: k for k, b in BOSSES.items()}
    assert len(want) == len(BOSSES), 'two sets name one boss'
    result = {fk: [] for fk in want}
    for name, path in plugin_paths():
        for fk in scan(path, set(want)):
            result[fk].append(name)
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(result, f, indent=1, sort_keys=True)
    for fk, chain in sorted(result.items(), key=lambda x: list(BOSSES).index(want[x[0]])):
        print('%-24s %-26s %s' % (want[fk], BOSSES[want[fk]]['name'], ' -> '.join(chain) or '(not found)'))
    print('->', OUT)


if __name__ == '__main__':
    sys.exit(main())
