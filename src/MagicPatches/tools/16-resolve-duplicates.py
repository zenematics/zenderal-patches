#!/usr/bin/env python3
"""Duplicate spells across the list's magic packs: take the redundant copies out of play (curator, 2026-12-05).

"Remove" here means not obtainable: the books and spells stay in their plugins, only their distribution goes.

  Magic Key I-III (Kata Spell Package)   Ondusi's Key is the list's lock spell. EGO's Kata patch puts the three
                                         tomes straight into the trader lists B/C/D, Emberlord's "sells all" lists
                                         and the loot lists B/C/D (Kata's own runtime injection lists are empty
                                         under EGO). Removed from all nine.
  Twister (Apocalypse)                   Prophecy's Druid talent grants Kittytails' Twister; Apocalypse's tome and
                                         scroll leave ZP_Apoc_Tomes_R100 and ZP_Apoc_Scrolls.
  Frost Nova, Shock Nova (Apocalypse)    Same names as Kata's Frost/Shock Nova lines. Renamed on every record that
                                         shows the name: spell, tome (title + text), scroll, staff, staff enchantment
                                         and the magic effects. Hoarfrost Burst (frost blast, strongest at its
                                         centre) and Thunder Ring (shockwave, strongest at its edge).
  Deep Storage (Apocalypse)              Kept, at a very high cost: BaseCost 80 -> 500 (manual cost, Expert tier).
Kata's Magic Package's Blink and Curse I-III are cut in Kata Fixes' copy of that pack's injection script (KataFixes).

Runs LAST among the Magic Patches steps: it edits files 02 (the spells) and 04 (the loot lists) write, and it writes
ObjectEffects/ files, which 08 wipes. Order: 02 -> 03 -> 11 -> 14, 04, 08, then 16.
Every edit is asserted by count. Inputs: reference/mods/{Apocalypse,KataEGOPatch,KataEmberlord} (serialized with
/spriggit-decompile-reference), and this plugin's own Spells/ and LeveledItems/ files.
"""
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
REF = os.path.join(ROOT, 'reference', 'mods')
ESP = os.path.join(ROOT, 'src', 'MagicPatches', 'MagicPatchesESP')
APO = 'Apocalypse - Magic of Skyrim.esp'
KSP = 'KataPUMBSpellPack.esp'
EMB = 'EGO SE - KataPUMB Spells - Emberlord sells all spells.esp'

MAGIC_KEY = [f'{h}:{KSP}' for h in ('0061B9', '0061CA', '0061D6')]     # Spell Tome: Magic Key (Rank I/II/III)
TWISTER = [f'03E09A:{APO}', f'039EE3:{APO}']                          # Twister tome, Twister scroll

# list -> (source: 'src' = this plugin's file, else a reference tree), the forms to drop, how many entries go
LISTS = {
    f'11820A:Skyrim.esm': ('KataEGOPatch', MAGIC_KEY, 1),        # _00ETraderSpellBooksLevelB
    f'1376C8:Skyrim.esm': ('KataEGOPatch', MAGIC_KEY, 1),        # _00ETraderSpellBooksLevelC
    f'14479B:Skyrim.esm': ('KataEGOPatch', MAGIC_KEY, 1),        # _00ETraderSpellBooksLevelD
    f'000801:{EMB}': ('KataEmberlord', MAGIC_KEY, 1),            # _00ETraderSpellBooksLevelBUSEALL
    f'000802:{EMB}': ('KataEmberlord', MAGIC_KEY, 1),            # _00ETraderSpellBooksLevelCUSEALL
    f'000803:{EMB}': ('KataEmberlord', MAGIC_KEY, 1),            # _00ETraderSpellBooksLevelDUSEALL
    f'13798D:Skyrim.esm': ('src', MAGIC_KEY, 1),                 # _00E_SpellBooksLootB (04's merge)
    f'1447A2:Skyrim.esm': ('src', MAGIC_KEY, 1),                 # _00E_SpellBooksLootC (04's merge)
    f'1447A3:Skyrim.esm': ('src', MAGIC_KEY, 1),                 # _00E_SpellBooksLootD (04's merge)
    f'1C1E75:{APO}': ('Apocalypse', TWISTER, 1),                 # ZP_Apoc_Tomes_R100
    f'1C1E76:{APO}': ('Apocalypse', TWISTER, 1),                 # ZP_Apoc_Scrolls
}

# Longest first, so "Frost Novas" is not caught by "Frost Nova".
RENAME = [('Frost Novas', 'Hoarfrost Bursts'), ('Frost Nova', 'Hoarfrost Burst'), ('Shock Nova', 'Thunder Ring')]
# record folder -> FormKey hex (all Apocalypse's) -> how many name strings the record carries
RENAMED = {
    'Spells': {'1347EE': 1, '00186D': 1},
    'Books': {'03DB29': 2, '03E093': 2},                                   # title + the tome's text
    'Scrolls': {'039402': 1, '039970': 1},
    'Weapons': {'0D08D1': 1},                                              # Staff of Frost Novas
    'ObjectEffects': {'0D08CD': 1, '0D08CF': 1},                           # the staff enchantments
    'MagicEffects': {'0D1E5B': 1, '0D1E5C': 1, '0D1E5E': 1, '0D1E61': 1, '023DF1': 1, '0D1E64': 1, '0D1E65': 1},
}
DEEP_STORAGE, DEEP_STORAGE_COST = '003907', 500

ENTRY = re.compile(r'^- Data:\r?\n(?:  +.*\r?\n)+', re.M)


def read(p):
    return open(p, encoding='utf-8', newline='').read()


def write(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(t)


def one(pattern):
    hits = glob.glob(pattern)
    assert len(hits) == 1, (pattern, hits)
    return hits[0]


def record(folder, fk):
    """The spells come from 02's overrides (cost ladder); every other renamed record from Apocalypse itself, which
    no other Magic Patches step overrides, so a rerun starts from the original names."""
    hexid, plugin = fk.split(':', 1)
    if folder == 'Spells':
        return one(os.path.join(ESP, folder, f'* - {hexid}_{plugin}.yaml'))
    return one(os.path.join(REF, 'Apocalypse', folder, f'* - {hexid}_{plugin}.yaml'))


# ------------------------------------------------------------------------------------------- distribution
for lst, (source, drop, expect) in LISTS.items():
    hexid, plugin = lst.split(':', 1)
    folder = os.path.join(ESP, 'LeveledItems') if source == 'src' else os.path.join(REF, source, 'LeveledItems')
    src = one(os.path.join(folder, f'* - {hexid}_{plugin}.yaml'))
    t = read(src)
    blocks = list(ENTRY.finditer(t))
    gone = [m for m in blocks if re.search(r'Reference: (.+?)\r?$', m.group(0), re.M).group(1) in drop]
    assert len(gone) == expect, (lst, len(gone), "loot lists already cut? rerun 04 first")
    for m in reversed(gone):
        t = t[:m.start()] + t[m.end():]
    assert len(ENTRY.findall(t)) == len(blocks) - expect, lst
    write(os.path.join(ESP, 'LeveledItems', os.path.basename(src)), t)
    print(f'{lst}: {len(blocks)} -> {len(blocks) - expect}  ({os.path.basename(src).split(" - ")[0]})')

# ------------------------------------------------------------------------------------------- renames
for folder, ids in RENAMED.items():
    for hexid, expect in ids.items():
        src = record(folder, f'{hexid}:{APO}')
        t = read(src)
        n = 0
        for old, new in RENAME:
            n += t.count(old)
            t = t.replace(old, new)
        assert n == expect, (folder, hexid, n, "spells already renamed? rerun 02 (and 03, 11, 14) first")
        assert not re.search(r'^EditorID: .*(Hoarfrost|Thunder Ring)', t, re.M)
        write(os.path.join(ESP, folder, os.path.basename(src)), t)
        name = re.search(r'^Name:\r?\n  TargetLanguage: English\r?\n  Value: (.+?)\r?$', t, re.M).group(1)
        print(f'{folder}/{hexid}: {name}')

# ------------------------------------------------------------------------------------------- Deep Storage
p = one(os.path.join(ESP, 'Spells', f'* - {DEEP_STORAGE}_{APO}.yaml'))
t = read(p)
assert re.search(r'^- ManualCostCalc\r?$', t, re.M), 'Deep Storage must be ManualCostCalc (run 02 first)'
t, n = re.subn(r'^BaseCost: \d+(?=\r?$)', f'BaseCost: {DEEP_STORAGE_COST}', t, flags=re.M)
assert n == 1
write(p, t)
print(f'Spells/{DEEP_STORAGE} Deep Storage: BaseCost {DEEP_STORAGE_COST}')
