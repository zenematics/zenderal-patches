#!/usr/bin/env python3
"""Magister Adrian Sunwright's tomes (The Sunfire's Light): retired spells out, Apocalypse + Triumvirate Cleric in.

The Sunfire's Light gives Sunwright two UseAll tome lists, both hooked into his chest through
_SFL_Sunwright_CustomMerchandise 000A03:
  _SFL_Sunwright_LightMagicTomes 000A06  CalculateFromAllLevelsLessThanOrEqualPlayer: every tome whose entry Level is at
                                        or below the player's level is in stock. Novice 1-7, Apprentice 10-17,
                                        Adept 20-25, Expert 30-35 (the mod's own entries).
  _SFL_Sunwright_MasterTomes 000A07     Global _SFL_MasterStockChanceNone 000A08 (100 until the mod's quest lowers it):
                                        the Master tier, all at Level 1.
Both were built from base Enderal's tomes, so four teach spells EGO retired (renamed *unused, "no longer used in the
Gameplay Overhaul"): Boon II _10E, Life Absorption II _10E and V _31E, Life Absorption VI _40E.

Curator (2026-12-04): drop those four; add Apocalypse's Light Magic tomes (its WB_R### books, 35) and Triumvirate's
Cleric tomes from the Destruction (holy fire) and Restoration schools (TVR_Cleric_D###/R###, 10). The Cleric Psionics
set (TVR_Cleric_I###) stays out: Psionics is forbidden in Enderal, and Triumvirate 2.0 places those five in a stash
instead. Tier from the book's EditorID digits: 000 -> Level 1, 025 -> 10, 050 -> 20, 075 -> 30 into 000A06; 100 into
000A07 at Level 1 (Sunwright's Master stock). Each override = The Sunfire's Light's record verbatim minus the retired
entries, plus the new ones appended. No tome Prophecy grants is among them (Prophecy grants Shadow, Druid and Shaman
spells only; asserted below).

Inputs (serialize with /spriggit-decompile-reference): reference/mods/SunfiresLight, Apocalypse, Triumvirate, EGO/esp,
reference/base/Skyrim + EnderalFS. Writes the two LeveledItems/*_The Sunfire's Light.esp.yaml files only.
"""
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
REF = os.path.join(ROOT, 'reference')
OUT = os.path.join(ROOT, 'src', 'MagicPatches', 'MagicPatchesESP', 'LeveledItems')
SFL = 'The Sunfire\'s Light.esp'
APO = 'Apocalypse - Magic of Skyrim.esp'
TVR = 'Triumvirate - Mage Archetypes.esp'
LIGHT_LIST, MASTER_LIST = '000A06', '000A07'
TIER_LEVEL = {'000': 1, '025': 10, '050': 20, '075': 30}          # '100' -> the Master list
EXPECTED = {'retired': 4, 'apocalypse': 35, 'cleric': 10}


def read(p):
    return open(p, encoding='utf-8', newline='').read()


def one(folder, pattern):
    hits = glob.glob(os.path.join(folder, pattern))
    assert len(hits) == 1, (folder, pattern, hits)
    return hits[0]


def index(*folders):
    """FormKey -> text, later folders winning (load order)."""
    out = {}
    for folder in folders:
        for p in glob.glob(os.path.join(folder, '*.yaml')):
            t = read(p)
            m = re.search(r'^FormKey: (.+?)\r?$', t, re.M)
            if m:
                out[m.group(1)] = t
    return out


books = index(*(os.path.join(REF, *p, 'Books') for p in (('base', 'Skyrim'), ('base', 'EnderalFS'), ('mods', 'EGO', 'esp'))))
spells = index(*(os.path.join(REF, *p, 'Spells') for p in (('base', 'Skyrim'), ('base', 'EnderalFS'), ('mods', 'EGO', 'esp'))))


def retired(book_fk):
    b = books.get(book_fk)
    if not b:
        return False
    sp = re.search(r'^\s+Spell: (.+?)\r?$', b, re.M)
    s = spells.get(sp.group(1)) if sp else None
    return bool(s) and bool(re.search(r'^EditorID: \S*unused\S*\r?$', s, re.M | re.I))


ENTRY = re.compile(r'^- Data:\r?\n(?:    .*\r?\n)+', re.M)


def entries(t):
    return [(m, re.search(r'Reference: (.+?)\r?$', m.group(0), re.M).group(1)) for m in ENTRY.finditer(t)]


def new_entry(level, fk):
    return f'- Data:\n    Level: {level}\n    Reference: {fk}\n    Count: 1\n'


def tomes(folder, regex):
    out = []
    for p in sorted(glob.glob(os.path.join(REF, 'mods', folder, 'Books', '*.yaml'))):
        t = read(p)
        ed = re.search(r'^EditorID: (\S+?)\r?$', t, re.M).group(1)
        m = re.match(regex, ed)
        if m and re.search(r'^\s+Spell: ', t, re.M):
            out.append((m.group('tier'), ed, re.search(r'^FormKey: (.+?)\r?$', t, re.M).group(1)))
    return out


apoc = tomes('Apocalypse', r'^WB_R(?P<tier>\d{3})_')
cleric = tomes('Triumvirate', r'^TVR_Cleric_[DR](?P<tier>\d{3})_')
assert len(apoc) == EXPECTED['apocalypse'], len(apoc)
assert len(cleric) == EXPECTED['cleric'], len(cleric)
assert all(fk.endswith(':' + APO) for _, _, fk in apoc) and all(fk.endswith(':' + TVR) for _, _, fk in cleric)
add = {LIGHT_LIST: [], MASTER_LIST: []}
for tier, ed, fk in apoc + cleric:
    if tier == '100':
        add[MASTER_LIST].append(new_entry(1, fk))
    else:
        add[LIGHT_LIST].append(new_entry(TIER_LEVEL[tier], fk))

dropped = 0
for hexid in (LIGHT_LIST, MASTER_LIST):
    src = one(os.path.join(REF, 'mods', 'SunfiresLight', 'LeveledItems'), f'* - {hexid}_{SFL}.yaml')
    t = read(src).replace('\r\n', '\n')
    before = entries(t)
    gone = [m for m, ref in before if retired(ref)]
    for m in reversed(gone):
        t = t[:m.start()] + t[m.end():]
    dropped += len(gone)
    present = {ref for _, ref in before}
    assert not any(re.search(r'Reference: (.+)', e).group(1) in present for e in add[hexid]), hexid
    t = t.rstrip('\n') + '\n' + ''.join(add[hexid])
    n = len(entries(t))
    assert n == len(before) - len(gone) + len(add[hexid]) and n <= 255, (hexid, n)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, os.path.basename(src)), 'w', encoding='utf-8', newline='\n') as f:
        f.write(t)
    print(f'{hexid}: {len(before)} - {len(gone)} retired + {len(add[hexid])} -> {n}  ({os.path.basename(src)[:-5]})')
assert dropped == EXPECTED['retired'], dropped
