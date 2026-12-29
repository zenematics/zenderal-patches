#!/usr/bin/env python3
"""Duplicate spells across the list's magic packs: take the redundant copies out of play (curator, 2026-12-05).

"Remove" here means not obtainable: the books and spells stay in their plugins, only their distribution goes.

  Magic Key I-III (Kata Spell Package)   Ondusi's Key is the list's lock spell. EGO's Kata patch puts the three
                                         tomes straight into the trader lists B/C/D, Emberlord's "sells all" lists
                                         and the loot lists B/C/D (Kata's own runtime injection lists are empty
                                         under EGO). Removed from all nine.
  Twister (Apocalypse)                   Prophecy's Druid talent grants Kittytails' Twister; Apocalypse's tome and
                                         scroll leave ZP_Apoc_Tomes_R100 and ZP_Apoc_Scrolls.
  Frost Nova, Shock Nova (Apocalypse)    Become Rank V of the Kata Spell Package's Frost Nova and Shock Nova lines
                                         (Rank IV: 35 / 46 damage, cost 56 / 79, Master). Apocalypse's mechanics
                                         stay: Frost Nova (Rank V) 46 damage, up to double (92) near the caster;
                                         Shock Nova (Rank V) 60, up to double (120) at its edge. Master tier
                                         (Destruction Master half-cost perk), cost 75 / 100. The tomes move next to
                                         Rank IV: out of Barnabas', Gabrielle's and the Adept/Expert loot lists,
                                         into the trader list D (level 15, as Rank IV) and the Master loot list.
                                         Names, tome titles and the two damage effects' descriptions updated.
  Deep Storage (Apocalypse)              Becomes Spectral Chest (Rank IV): Enderal's Spectral Chest I-III open a
                                         weight-capped chest (15/30/55 + Mentalism), Deep Storage an unlimited one.
                                         Renamed on the spell, tome (title + text), effect (name + description),
                                         scroll and the container (its name titles the window that opens), and
                                         priced very high: BaseCost 80 -> 500 (Ranks I-III: 75/110/162; Expert).
Kata's Magic Package's Blink and Curse I-III are cut in Kata Fixes' copy of that pack's injection script (KataFixes).

Runs LAST among the Magic Patches steps: it edits files 02 (the spells) and 04 (the loot lists) write.
Order: 02 -> 03 -> 11 -> 14, 04, 08, then 16.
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

FROST_BOOK, SHOCK_BOOK = f'03DB29:{APO}', f'03E093:{APO}'
FS = 'Enderal - Forgotten Stories.esm'

# list -> (source: 'src' = this plugin's file, else a reference tree), forms to drop, how many entries go, entries to add
LISTS = {
    f'11820A:Skyrim.esm': ('KataEGOPatch', MAGIC_KEY, 1, []),     # _00ETraderSpellBooksLevelB
    f'1376C8:Skyrim.esm': ('KataEGOPatch', MAGIC_KEY, 1, []),     # _00ETraderSpellBooksLevelC
    f'14479B:Skyrim.esm': ('KataEGOPatch', MAGIC_KEY, 1,          # _00ETraderSpellBooksLevelD: + the Rank V tomes
                           [(15, FROST_BOOK), (15, SHOCK_BOOK)]),
    f'000801:{EMB}': ('KataEmberlord', MAGIC_KEY, 1, []),         # _00ETraderSpellBooksLevelBUSEALL
    f'000802:{EMB}': ('KataEmberlord', MAGIC_KEY, 1, []),         # _00ETraderSpellBooksLevelCUSEALL
    f'000803:{EMB}': ('KataEmberlord', MAGIC_KEY, 1, []),         # _00ETraderSpellBooksLevelDUSEALL
    f'13798D:Skyrim.esm': ('src', MAGIC_KEY, 1, []),              # _00E_SpellBooksLootB (04's merge)
    f'1447A2:Skyrim.esm': ('src', MAGIC_KEY, 1, []),              # _00E_SpellBooksLootC (04's merge)
    f'1447A3:Skyrim.esm': ('src', MAGIC_KEY, 1, []),              # _00E_SpellBooksLootD (04's merge)
    f'1C1E73:{APO}': ('Apocalypse', [FROST_BOOK], 1, []),         # ZP_Apoc_Tomes_R050
    f'1C1E74:{APO}': ('Apocalypse', [SHOCK_BOOK], 1, []),         # ZP_Apoc_Tomes_R075
    f'1C1E75:{APO}': ('Apocalypse', TWISTER, 1,                   # ZP_Apoc_Tomes_R100: + the Rank V tomes
                      [(1, FROST_BOOK), (1, SHOCK_BOOK)]),
    f'1C1E76:{APO}': ('Apocalypse', TWISTER, 1, []),              # ZP_Apoc_Scrolls
    f'030302:{FS}': ('Apocalypse', [FROST_BOOK], 1, []),          # Barnabas_CustomMerchandise
    f'0302D5:{FS}': ('Apocalypse', [SHOCK_BOOK], 1, []),          # GabrielleFunkenfrst_CustomMerchandise
}

MASTER_HALF_COST = '0C44C2:Skyrim.esm'      # Destruction Master, as Kata's Rank IV and Apocalypse's 100 tier
# spell hex -> name, BaseCost, {effect hex: magnitude}; the slow / disintegrate riders stay as they are
NOVAS = {
    '1347EE': ('Frost Nova (Rank V)', 75, {'0D1E5B': 46, '0D1E5C': 23, '0D1E5E': 23}),
    '00186D': ('Shock Nova (Rank V)', 100, {'0D1E61': 60, '0D1E64': 30, '0D1E65': 30}),
}
# tome hex -> (old title, new title, gold value: Apocalypse's Master tomes are 355-425)
TOMES = {'03DB29': ('Frost Nova', 'Frost Nova (Rank V)', 380), '03E093': ('Shock Nova', 'Shock Nova (Rank V)', 400)}
# the main damage effect's text: <mag> is the base damage
DESCRIPTIONS = {
    '0D1E5B': ('Radial frost explosion that deals <mag> damage to Health and Stamina. Closer targets take up to x<2> damage.',
               'Frost explosion around the caster that deals <mag> damage to Health and Stamina, up to double to '
               'targets close to the caster.'),
    '0D1E61': ('Radial shockwave that deals <mag> damage to Health and Magicka. Those along the edge take up to x<2> damage.',
               'Shockwave around the caster that deals <mag> damage to Health and Magicka, up to double to targets '
               'at its edge.'),
}
DEEP_STORAGE, DEEP_STORAGE_COST = '003907', 500
DEEP_STORAGE_NAME = 'Spectral Chest (Rank IV)'
# Apocalypse record -> [(old, new)], each asserted once
DEEP_STORAGE_RENAMES = {
    ('Books', '03C525'): [("'Spell Tome: Deep Storage'", "'Spell Tome: Spectral Chest (Rank IV)'"),
                          ('    Deep Storage', '    Spectral Chest (Rank IV)')],
    ('MagicEffects', '085008'): [('Value: Deep Storage', 'Value: Spectral Chest'),
                                 ('Grants access to an infinite underground storage space.',
                                  'Opens a magical chest with no limit on what it can hold.')],
    ('Scrolls', '03A45D'): [('Scroll of Deep Storage', 'Scroll of Spectral Chest')],
    ('Containers', '085009'): [('Value: Deep Storage', 'Value: Spectral Chest')],
}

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


# ------------------------------------------------------------------------------------------- distribution
for lst, (source, drop, expect, add) in LISTS.items():
    hexid, plugin = lst.split(':', 1)
    folder = os.path.join(ESP, 'LeveledItems') if source == 'src' else os.path.join(REF, source, 'LeveledItems')
    src = one(os.path.join(folder, f'* - {hexid}_{plugin}.yaml'))
    t = read(src)
    blocks = list(ENTRY.finditer(t))
    gone = [m for m in blocks if re.search(r'Reference: (.+?)\r?$', m.group(0), re.M).group(1) in drop]
    assert len(gone) == expect, (lst, len(gone), "loot lists already cut? rerun 04 first")
    for m in reversed(gone):
        t = t[:m.start()] + t[m.end():]
    nl = '\r\n' if '\r\n' in t else '\n'
    last = list(ENTRY.finditer(t))[-1]
    present = {re.search(r'Reference: (.+?)\r?$', m.group(0), re.M).group(1) for m in ENTRY.finditer(t)}
    assert not any(fk in present for _, fk in add), lst
    new = ''.join(f'- Data:{nl}    Level: {lv}{nl}    Reference: {fk}{nl}    Count: 1{nl}' for lv, fk in add)
    t = t[:last.end()] + new + t[last.end():]
    n = len(ENTRY.findall(t))
    assert n == len(blocks) - expect + len(add), lst
    write(os.path.join(ESP, 'LeveledItems', os.path.basename(src)), t)
    print(f'{lst}: {len(blocks)} - {expect} + {len(add)} -> {n}  ({os.path.basename(src).split(" - ")[0]})')

# ------------------------------------------------------------------------------------------- Rank V novas
def sub1(pattern, repl, text, what):
    text, n = re.subn(pattern, repl, text, flags=re.M)
    assert n == 1, (what, pattern, n)
    return text


for hexid, (name, cost, mags) in NOVAS.items():
    p = one(os.path.join(ESP, 'Spells', f'* - {hexid}_{APO}.yaml'))      # 02's override
    t = read(p)
    assert '(Rank V)' not in t, f'{hexid} already Rank V: rerun 02 (and 03, 11, 14) first'
    t = sub1(r'^(Name:\r?\n  TargetLanguage: English\r?\n  Value: ).+?(?=\r?$)', r'\g<1>' + name, t, hexid)
    t = sub1(r'^BaseCost: \d+(?=\r?$)', f'BaseCost: {cost}', t, hexid)
    t = sub1(r'^HalfCostPerk: .+?(?=\r?$)', f'HalfCostPerk: {MASTER_HALF_COST}', t, hexid)
    for eff, mag in mags.items():
        t = sub1(rf'(^- BaseEffect: {eff}:{re.escape(APO)}\r?\n  Data:\r?\n    Magnitude: )[\d.]+(?=\r?$)',
                 rf'\g<1>{mag}', t, (hexid, eff))
    write(p, t)
    print(f'Spells/{hexid}: {name}, cost {cost}, {mags}')

for hexid, (old, new, value) in TOMES.items():
    src = one(os.path.join(REF, 'Apocalypse', 'Books', f'* - {hexid}_{APO}.yaml'))
    t = read(src)
    t = sub1(rf"^  Value: 'Spell Tome: {old}'(?=\r?$)", f"  Value: 'Spell Tome: {new}'", t, hexid)
    t = sub1(rf'^    {old}(?=\r?$)', f'    {new}', t, hexid)                     # the tome's text
    t = sub1(r'^Value: \d+(?=\r?$)', f'Value: {value}', t, hexid)
    write(os.path.join(ESP, 'Books', os.path.basename(src)), t)
    print(f'Books/{hexid}: Spell Tome: {new}, {value} gold')

for hexid, (old, new) in DESCRIPTIONS.items():
    src = one(os.path.join(REF, 'Apocalypse', 'MagicEffects', f'* - {hexid}_{APO}.yaml'))
    t = read(src)
    assert t.count(old) == 1, hexid
    write(os.path.join(ESP, 'MagicEffects', os.path.basename(src)), t.replace(old, new))
    print(f'MagicEffects/{hexid}: description')

# ------------------------------------------------------------------------------------------- Deep Storage
p = one(os.path.join(ESP, 'Spells', f'* - {DEEP_STORAGE}_{APO}.yaml'))
t = read(p)
assert re.search(r'^- ManualCostCalc\r?$', t, re.M), 'Deep Storage must be ManualCostCalc (run 02 first)'
t, n = re.subn(r'^BaseCost: \d+(?=\r?$)', f'BaseCost: {DEEP_STORAGE_COST}', t, flags=re.M)
assert n == 1
t, n = re.subn(r'^(Name:\r?\n  TargetLanguage: English\r?\n  Value: )Deep Storage(?=\r?$)', r'\g<1>' + DEEP_STORAGE_NAME,
               t, flags=re.M)
assert n == 1, 'Deep Storage already renamed? rerun 02 first'
write(p, t)
print(f'Spells/{DEEP_STORAGE}: {DEEP_STORAGE_NAME}, BaseCost {DEEP_STORAGE_COST}')
for (folder, hexid), pairs in DEEP_STORAGE_RENAMES.items():
    src = one(os.path.join(REF, 'Apocalypse', folder, f'* - {hexid}_{APO}.yaml'))
    t = read(src)
    for old, new in pairs:
        assert t.count(old) == 1, (folder, hexid, old)
        t = t.replace(old, new)
    write(os.path.join(ESP, folder, os.path.basename(src)), t)
    print(f'{folder}/{hexid}: renamed')
