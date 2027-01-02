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

Curator (2026-12-05): Sunwright's quest unlocks the Master list, so it should hold every Master Light Magic spell the
list makes obtainable (the website's Light Magic page, live ranks only); a Master spell's lower ranks go into 000A06 so
he stocks them from the start, at their tier's level. Missing until now: Kata's Aegis I-IV and Holy Sun Burst I-III (the
Spell Package lines EGO's Kata patch distributes) and Triumvirate's Spirit of the Sun and Shield of Awe (Druid/Shaman
Master tomes; not Prophecy grants: Prophecy keeps them in TVR_Tomes_Litem_All). EXTRA lists them; each tome's name
is asserted, so a renamed rank fails here.

Inputs (serialize with /spriggit-decompile-reference): reference/mods/SunfiresLight, Apocalypse, Triumvirate, EGO/esp,
reference/base/Skyrim + EnderalFS, plus Magic Patches' own Books and Spells. Run after Magic Patches 02-14, before its
24 (which reads the Master list). Writes the two LeveledItems/*_Master Tomes - Sunfire's Light.esp.yaml files only.

In Zenderal - Master Tomes Patch.esp since 2026-12-28 (Magic Patches' tools/15 before): the quest mod loads near the end
of the list, after everything that must load after Magic Patches, so Magic Patches cannot master it.
"""
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
REF = os.path.join(ROOT, 'reference')
OUT = os.path.join(ROOT, 'src', 'MasterTomesPatch', 'MasterTomesPatchESP', 'LeveledItems')
SFL = 'Master Tomes - Sunfire\'s Light.esp'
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

KSP = 'KataPUMBSpellPack.esp'
# tome FormKey, the tome's name as the winning record has it, Sunwright list level (None = the Master list)
EXTRA = [
    (f'00D239:{KSP}', 'Aegis (Rank I)', 10), (f'00D23B:{KSP}', 'Aegis (Rank II)', 20),
    (f'00D23C:{KSP}', 'Aegis (Rank III)', 30), (f'00D23D:{KSP}', 'Aegis (Rank IV)', None),
    (f'006190:{KSP}', 'Holy Sun Burst (Rank I)', 20), (f'006194:{KSP}', 'Holy Sun Burst (Rank II)', 30),
    (f'006198:{KSP}', 'Holy Sun Burst (Rank III)', None),
    (f'41EC89:{TVR}', 'Spirit of the Sun', None), (f'414A04:{TVR}', 'Shield of Awe', None),
]


def tome_name(fk):
    hexid, plugin = fk.split(':', 1)
    for tree in ('KataEGOPatch', 'KataPUMB', 'Triumvirate'):
        hits = glob.glob(os.path.join(REF, 'mods', tree, 'Books', f'* - {hexid}_{plugin}.yaml'))
        if hits:
            return re.search(r"^  Value: '?Spell Tome: (.+?)'?\r?$", read(hits[0]), re.M).group(1)
    raise SystemExit(f'{fk} not in reference')


for fk, name, level in EXTRA:
    assert tome_name(fk) == name, (fk, tome_name(fk), name)
    if level is None:
        add[MASTER_LIST].append(new_entry(1, fk))
    else:
        add[LIGHT_LIST].append(new_entry(level, fk))

# Curator (2026-12-05): Master Light Magic tomes are Sunwright's alone, after his quest (tools/24 takes them out of every
# other source). The mod files Elixir IV with his level-gated tomes (Level 35); it moves to the Master list.
MOVE_TO_MASTER = ['01FEB2:Enderal - Forgotten Stories.esm']
add[MASTER_LIST] += [new_entry(1, fk) for fk in MOVE_TO_MASTER]

# Curator (2026-12-05): Sunwright sells Light Magic only, and a Novice/Apprentice spell only if it is a rank of a line
# that reaches a Master rank (Blessing of Life I and II stay; Wild Healing and Turn Undead I-II, whose line stops at
# Expert, go). School and tier come from the winning spell's half-cost perk (EGO's and our
# reschooling tools keep it in step with the spell's school); "ranked" = "(Rank N)" in the spell's name.
LIGHT_PERKS = {'0F2CAA': 'Novice', '0C44C7': 'Apprentice', '0C44C8': 'Adept', '0C44C9': 'Expert', '0C44CA': 'Master'}
ESP = os.path.join(ROOT, 'src', 'MagicPatches', 'MagicPatchesESP')
TREES = [('base', 'Skyrim'), ('base', 'EnderalFS'), ('mods', 'EGO', 'esp'), ('mods', 'KataPUMB'), ('mods', 'KataEGOPatch'),
         ('mods', 'Apocalypse'), ('mods', 'Triumvirate'), ('mods', 'TriumvirateEnderalPatch')]
all_books = index(*(os.path.join(REF, *p, 'Books') for p in TREES), os.path.join(ESP, 'Books'))
all_spells = index(*(os.path.join(REF, *p, 'Spells') for p in TREES), os.path.join(ESP, 'Spells'))


def info(book_fk):
    """(spell name, Light Magic tier or None) of a tome, from the winning spell record."""
    sp = re.search(r'^\s+Spell: (.+?)\r?$', all_books[book_fk], re.M).group(1)
    s = all_spells[sp]
    name = re.search(r"^Name:\r?\n(?:  .*\r?\n)*?\s+(?:Value|String): '?(.+?)'?\r?$", s, re.M).group(1)
    perk = re.search(r'^HalfCostPerk: ([0-9A-F]{6}):Skyrim\.esm\r?$', s, re.M).group(1)
    return name, LIGHT_PERKS.get(perk)


def line(name):
    return name.split(' (Rank ')[0]


def stocked(book_fk):
    """(keep?, why) for a tome on Sunwright's lists."""
    name, tier = info(book_fk)
    if not tier:
        return False, f'{name}: not Light Magic'
    if tier in ('Novice', 'Apprentice') and ('(Rank ' not in name or line(name) not in MASTER_LINES):
        return False, f'{name}: {tier}, ' + ('unranked' if '(Rank ' not in name else 'line stops below Master')
    return True, name


EXPECTED['off_school'] = 8          # Triumvirate's 5 holy fire (Elementalism), Protection from Magic I-III (Mentalism)
EXPECTED['unranked_low'] = 17      # 11 unranked (Mystic Wind too since Apocalypse 10.4.1: Kurro always stocks it) + 6 ranks of lines that stop below Master (curator, same day:
#                                   Circle of Protection, Life Absorption, Turn Undead I-II)
# Ranked lines that reach a Master rank: every ranked Master tome on either list (his Master list holds them all)
refs = [re.search(r'Reference: (.+)', e).group(1) for e in add[LIGHT_LIST] + add[MASTER_LIST]]
for hexid in (LIGHT_LIST, MASTER_LIST):
    refs += [r for _, r in entries(read(one(os.path.join(REF, 'mods', 'SunfiresLight', 'LeveledItems'),
                                             f'* - {hexid}_{SFL}.yaml')).replace('\r\n', '\n')) if not retired(r)]
MASTER_LINES = {line(n) for n, tier in map(info, refs) if tier == 'Master' and '(Rank ' in n}
off = {'not Light Magic': 0, 'unranked': 0}
dropped = moved = 0
for hexid in (LIGHT_LIST, MASTER_LIST):
    src = one(os.path.join(REF, 'mods', 'SunfiresLight', 'LeveledItems'), f'* - {hexid}_{SFL}.yaml')
    t = read(src).replace('\r\n', '\n')
    before = entries(t)
    gone = [m for m, ref in before if retired(ref)]
    move = [m for m, ref in before if hexid == LIGHT_LIST and ref in MOVE_TO_MASTER]
    for m in sorted(gone + move, key=lambda m: m.start(), reverse=True):
        t = t[:m.start()] + t[m.end():]
    dropped += len(gone)
    moved += len(move)
    gone = gone + move
    present = {ref for _, ref in before}
    assert not any(re.search(r'Reference: (.+)', e).group(1) in present for e in add[hexid]), hexid
    t = t.rstrip('\n') + '\n' + ''.join(add[hexid])
    n = len(entries(t))
    assert n == len(before) - len(gone) + len(add[hexid]) and n <= 255, (hexid, n)
    cut = []
    for m, ref in entries(t):
        keep, why = stocked(ref)
        if not keep:
            cut.append(m)
            off['not Light Magic' if why.endswith('not Light Magic') else 'unranked'] += 1
            print(f'  {hexid} out: {why}')
    for m in reversed(cut):
        t = t[:m.start()] + t[m.end():]
    n -= len(cut)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, os.path.basename(src)), 'w', encoding='utf-8', newline='\n') as f:
        f.write(t)
    print(f'{hexid}: {len(before)} - {len(gone)} retired + {len(add[hexid])} -> {n}  ({os.path.basename(src)[:-5]})')
assert dropped == EXPECTED['retired'], dropped
assert moved == len(MOVE_TO_MASTER), moved
assert off == {'not Light Magic': EXPECTED['off_school'], 'unranked': EXPECTED['unranked_low']}, off
