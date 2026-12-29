#!/usr/bin/env python3
"""TEMPORARY: no merchant sells a Triumvirate tome (curator, 2026-12-29).

Some Triumvirate spells are moving into Prophecy's perk tree and it is not settled which, so all of them leave the
shops until it is. This is the last step of the chain: it takes the tomes out of the finished merchant lists of Magic
Patches and Master Tomes Patch. Nothing else reaches a merchant (traced in the installed list, 2026-12-29).

Left alone: the staves on those lists (they teach nothing), the Psionics stash in the Sun Temple's vault, the Myths and
Legends reward chest (Prophecy owns it), and the tomes' prices. exclusive-tomes.json still names the Master tomes, so
they do not slip back into other loot.

To bring them back: take the spells Prophecy grants out of the tables in 19-24 and Master Tomes Patch 01, then rerun
Magic Patches 19-24 and Master Tomes Patch 01 and 02 in the usual order without this step. To keep only some of them
off sale, list those in HOLD instead of None and run this last.

--check: writes nothing, fails if a merchant list still sells a held tome.
"""
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
TVR = 'Triumvirate - Mage Archetypes.esp'
HOLD = None                                     # None = every Triumvirate tome, or a set of FormKeys
LISTS = {                                       # list -> Triumvirate tomes the generators put in it
    'MagicPatches': {'0302F7': 4, '0302FE': 22, '0302F1': 9, '0302ED': 7, '000811': 3, '000812': 4, '000813': 2},
    'MasterTomesPatch': {'000A06': 2, '000A07': 3, '000B05': 2},
}
ENTRY = re.compile(r'^- Data:\r?\n(?:    .*\r?\n)+', re.M)


def read(p):
    return open(p, encoding='utf-8', newline='').read()


books = {}
for p in glob.glob(os.path.join(ROOT, 'reference', 'mods', 'Triumvirate', 'Books', '*.yaml')):
    t = read(p)
    if re.search(r'^\s+Spell: ', t, re.M):
        books[re.search(r'^FormKey: (.+?)\r?$', t, re.M).group(1)] = re.search(r'^EditorID: (.+?)\r?$', t, re.M).group(1)
assert len(books) > 70 and (HOLD is None or HOLD <= set(books)), len(books)
held = set(books) if HOLD is None else HOLD

total, off = 0, set()
for patch, lists in LISTS.items():
    folder = os.path.join(ROOT, 'src', patch, f'{patch}ESP', 'LeveledItems')
    for p in sorted(glob.glob(os.path.join(folder, '*.yaml'))):
        hexid = re.search(r' - ([0-9A-F]{6})_', os.path.basename(p)).group(1)
        t = read(p)
        gone = [(m, fk) for m in ENTRY.finditer(t)
                for fk in [re.search(r'Reference: (.+?)\r?$', m.group(0), re.M).group(1)] if fk in held]
        if TVR in os.path.basename(p) or not gone:      # Triumvirate's own bundles hang on no merchant
            continue
        assert hexid in lists, f'{os.path.basename(p)} sells {len(gone)} held tomes and is not in LISTS'
        assert '--check' not in sys.argv, f'{os.path.basename(p)} still sells {len(gone)} held tomes: run this step last'
        assert HOLD is not None or len(gone) == lists[hexid], (hexid, len(gone), lists[hexid])
        for m, fk in reversed(gone):
            t = t[:m.start()] + t[m.end():]
            off.add(fk)
        assert ENTRY.search(t), hexid
        with open(p, 'w', encoding='utf-8', newline='') as f:
            f.write(t)
        total += len(gone)
        print(f'{os.path.basename(p)[:-5]}: -{len(gone)}, {len(ENTRY.findall(t))} left')
print('no merchant sells a held tome' if not total else f'{total} entries, {len(off)} tomes off sale')
