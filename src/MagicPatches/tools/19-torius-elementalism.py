#!/usr/bin/env python3
"""Torius Flamedrink (Sun Temple) sells Elementalism, Sunwright's shape (curator, 2026-12-05).

Like Magister Adrian Sunwright's Light Magic (Master Tomes Patch tools/01): every Master Elementalism spell players can get, the lower ranks
of those lines, his other Elementalism tomes, and no Novice/Apprentice spell that is not a rank of a line. Master
Elementalism is his alone (tools/24 takes it out of every other source); no quest lock, the Master tier opens at Level 15
as on the trader lists. Curator's choices: Mystical tomes only if Elementalism (Blizzard, Cannonade, Thunderclap), and
Triumvirate's tome bundles stay at Torius as they are (he is their only merchant; that keeps its Druid/Shaman Light
Magic and Mentalism spells and the Cleric holy fire, Solar Ray and Holy Fire included).

  ZP_Torius_ElementalismTomes 000810 (new, UseAll + CalculateFromAllLevelsLessThanOrEqualPlayer): TOMES below.
    Novice-Expert at Level 1, Master 15 (the trader lists' A-C and D levels), Mystical 20 (EGO's Mystical list).
  TuriousFlammentrunk_CustomMerchandise 0302FE (override): Triumvirate's record with its bundles replaced by their tomes
    (always in stock), + 000810.
Kata Fixes' tools/01 takes the shared trader lists A-D, Mark/Return and EGO's Mystical list out of his chest 118050.

TOMES was taken from the website importer's trace of the installed list plus this branch (2026-12-05): Torius' former
Elementalism stock (trader lists A-D, the Mystical list) and every live Master Elementalism tome; each row's spell name,
school (Destruction half-cost perk) and tier are asserted against the winning records here.
"""
import collections
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
REF = os.path.join(ROOT, 'reference')
ESP = os.path.join(ROOT, 'src', 'MagicPatches', 'MagicPatchesESP')
LI = os.path.join(ESP, 'LeveledItems')
ME = 'Zenderal - Magic Patches.esp'
TORIUS_LIST = f'000810:{ME}'
# Curator (2026-12-05): two Master tomes are not sold at all, only carried by one enemy each (tools/24 strips them from
# every list): Chain Lightning III by Myths and Legends VI's Seeker DLC2EncSeeker01, Fireball III by EGO's dragon
# _40E_Drache 127B47. They stay in TOMES (still asserted) but are left out of Torius' list.
# Same day: Thrumming Stone (the Blind Miner) and Volcano (the Ash Widow) go to two Myths and Legends quest creatures,
# by SPID (spid/Zenderal - Myths and Legends Tomes_DISTR.ini; tools/24 lists all of them).
ENEMY_ONLY = {'134821:Skyrim.esm': 'Chain Lightning (Rank III)', '13E3CE:Skyrim.esm': 'Fireball (Rank III)',
              '03C530:Apocalypse - Magic of Skyrim.esp': 'Thrumming Stone',
              '047345:Apocalypse - Magic of Skyrim.esp': 'Volcano'}
LEVEL = {'Novice': 1, 'Apprentice': 1, 'Adept': 1, 'Expert': 1, 'Master': 15, 'Mystical': 20}
ELEM_PERKS = {'0F2CA8': 'Novice', '0C44BF': 'Apprentice', '0C44C0': 'Adept', '0C44C1': 'Expert', '0C44C2': 'Master'}

# tome FormKey, spell name, tier
TOMES = [
    ('031E11:Skyrim.esm', 'Blazing Spark (Rank I)', 'Novice'),
    ('0142EB:KataPUMBSpellPack.esp', 'Chilling Touch (Rank I)', 'Novice'),
    ('0142E5:KataPUMBSpellPack.esp', 'Fiery Touch (Rank I)', 'Novice'),
    ('0725EF:Skyrim.esm', 'Firebolt (Rank I)', 'Novice'),
    ('044F13:Skyrim.esm', 'Flame Bite (Rank I)', 'Novice'),
    ('051529:Skyrim.esm', 'Grounding (Rank I)', 'Novice'),
    ('02A426:Skyrim.esm', 'Ice Breath (Rank I)', 'Novice'),
    ('0672AB:Skyrim.esm', 'Ice Spike (Rank I)', 'Novice'),
    ('0142EC:KataPUMBSpellPack.esp', 'Static Touch (Rank I)', 'Novice'),
    ('08565B:Skyrim.esm', 'Blazing Spark (Rank II)', 'Apprentice'),
    ('0142ED:KataPUMBSpellPack.esp', 'Chilling Touch (Rank II)', 'Apprentice'),
    ('0142F1:KataPUMBSpellPack.esp', 'Fiery Touch (Rank II)', 'Apprentice'),
    ('006150:KataPUMBSpellPack.esp', 'Fire Nova (Rank I)', 'Apprentice'),
    ('085657:Skyrim.esm', 'Firebolt (Rank II)', 'Apprentice'),
    ('12E139:Skyrim.esm', 'Flame Bite (Rank II)', 'Apprentice'),
    ('006151:KataPUMBSpellPack.esp', 'Frost Nova (Rank I)', 'Apprentice'),
    ('12E131:Skyrim.esm', 'Grounding (Rank II)', 'Apprentice'),
    ('12E135:Skyrim.esm', 'Ice Breath (Rank II)', 'Apprentice'),
    ('12E151:Skyrim.esm', 'Ice Spike (Rank II)', 'Apprentice'),
    ('006152:KataPUMBSpellPack.esp', 'Shock Nova (Rank I)', 'Apprentice'),
    ('0142F5:KataPUMBSpellPack.esp', 'Static Touch (Rank II)', 'Apprentice'),
    ('12E14D:Skyrim.esm', 'Blazing Spark (Rank III)', 'Adept'),
    ('085660:Skyrim.esm', 'Chain Lightning (Rank I)', 'Adept'),
    ('0142EE:KataPUMBSpellPack.esp', 'Chilling Touch (Rank III)', 'Adept'),
    ('0142F2:KataPUMBSpellPack.esp', 'Fiery Touch (Rank III)', 'Adept'),
    ('006156:KataPUMBSpellPack.esp', 'Fire Nova (Rank II)', 'Adept'),
    ('144796:Skyrim.esm', 'Fire Rune (Rank I)', 'Adept'),
    ('08565A:Skyrim.esm', 'Fireball (Rank I)', 'Adept'),
    ('12E149:Skyrim.esm', 'Firebolt (Rank III)', 'Adept'),
    ('12E13B:Skyrim.esm', 'Flame Bite (Rank III)', 'Adept'),
    ('006157:KataPUMBSpellPack.esp', 'Frost Nova (Rank II)', 'Adept'),
    ('144795:Skyrim.esm', 'Frost Rune (Rank I)', 'Adept'),
    ('08565F:Skyrim.esm', 'Frostwind (Rank I)', 'Adept'),
    ('12E133:Skyrim.esm', 'Grounding (Rank III)', 'Adept'),
    ('12E137:Skyrim.esm', 'Ice Breath (Rank III)', 'Adept'),
    ('12E152:Skyrim.esm', 'Ice Spike (Rank III)', 'Adept'),
    ('144797:Skyrim.esm', 'Lightning Rune (Rank I)', 'Adept'),
    ('006159:KataPUMBSpellPack.esp', 'Shock Nova (Rank II)', 'Adept'),
    ('0142F6:KataPUMBSpellPack.esp', 'Static Touch (Rank III)', 'Adept'),
    ('12E14E:Skyrim.esm', 'Blazing Spark (Rank IV)', 'Expert'),
    ('12E14F:Skyrim.esm', 'Blazing Spark (Rank V)', 'Expert'),
    ('134823:Skyrim.esm', 'Chain Lightning (Rank II)', 'Expert'),
    ('0142EF:KataPUMBSpellPack.esp', 'Chilling Touch (Rank IV)', 'Expert'),
    ('0142F3:KataPUMBSpellPack.esp', 'Fiery Touch (Rank IV)', 'Expert'),
    ('11A50F:Skyrim.esm', 'Fire Cloak', 'Expert'),
    ('00615D:KataPUMBSpellPack.esp', 'Fire Nova (Rank III)', 'Expert'),
    ('144799:Skyrim.esm', 'Fire Rune (Rank II)', 'Expert'),
    ('13E3CC:Skyrim.esm', 'Fireball (Rank II)', 'Expert'),
    ('12E14A:Skyrim.esm', 'Firebolt (Rank IV)', 'Expert'),
    ('12E14B:Skyrim.esm', 'Firebolt (Rank V)', 'Expert'),
    ('00615E:KataPUMBSpellPack.esp', 'Frost Nova (Rank III)', 'Expert'),
    ('144798:Skyrim.esm', 'Frost Rune (Rank II)', 'Expert'),
    ('14485A:Skyrim.esm', 'Frostwind (Rank II)', 'Expert'),
    ('12E153:Skyrim.esm', 'Ice Spike (Rank IV)', 'Expert'),
    ('12E154:Skyrim.esm', 'Ice Spike (Rank V)', 'Expert'),
    ('11A50E:Skyrim.esm', 'Lightning Cowl', 'Expert'),
    ('14479A:Skyrim.esm', 'Lightning Rune (Rank II)', 'Expert'),
    ('006160:KataPUMBSpellPack.esp', 'Shock Nova (Rank III)', 'Expert'),
    ('0142F7:KataPUMBSpellPack.esp', 'Static Touch (Rank IV)', 'Expert'),
    ('14479F:Skyrim.esm', 'Wall of Flames', 'Expert'),
    ('1447A0:Skyrim.esm', 'Wall of Frost', 'Expert'),
    ('1447A1:Skyrim.esm', 'Wall of LIghtning', 'Expert'),
    ('11A50D:Skyrim.esm', 'Winter Skin', 'Expert'),
    ('03E095:Apocalypse - Magic of Skyrim.esp', 'Apocalypse', 'Master'),
    ('12E150:Skyrim.esm', 'Blazing Spark (Rank VI)', 'Master'),
    ('134821:Skyrim.esm', 'Chain Lightning (Rank III)', 'Master'),
    ('0142F0:KataPUMBSpellPack.esp', 'Chilling Touch (Rank V)', 'Master'),
    ('089704:Apocalypse - Magic of Skyrim.esp', 'Control Weather', 'Master'),
    ('03E099:Apocalypse - Magic of Skyrim.esp', 'Cyclonic Rift', 'Master'),
    ('0142F4:KataPUMBSpellPack.esp', 'Fiery Touch (Rank V)', 'Master'),
    ('03E096:Apocalypse - Magic of Skyrim.esp', 'Fingers of the Mountain', 'Master'),
    ('006165:KataPUMBSpellPack.esp', 'Fire Nova (Rank IV)', 'Master'),
    ('13E3CE:Skyrim.esm', 'Fireball (Rank III)', 'Master'),
    ('12E14C:Skyrim.esm', 'Firebolt (Rank VI)', 'Master'),
    ('03E097:Apocalypse - Magic of Skyrim.esp', 'Flamestrike', 'Master'),
    ('05E219:Apocalypse - Magic of Skyrim.esp', 'Forbidden Sun', 'Master'),
    ('006166:KataPUMBSpellPack.esp', 'Frost Nova (Rank IV)', 'Master'),
    ('03DB29:Apocalypse - Magic of Skyrim.esp', 'Frost Nova (Rank V)', 'Master'),
    ('14485C:Skyrim.esm', 'Frostwind (Rank III)', 'Master'),
    ('03E098:Apocalypse - Magic of Skyrim.esp', 'Frozen Orb', 'Master'),
    ('08970A:Apocalypse - Magic of Skyrim.esp', 'Howling Blast', 'Master'),
    ('12E155:Skyrim.esm', 'Ice Spike (Rank VI)', 'Master'),
    ('006168:KataPUMBSpellPack.esp', 'Shock Nova (Rank IV)', 'Master'),
    ('03E093:Apocalypse - Magic of Skyrim.esp', 'Shock Nova (Rank V)', 'Master'),
    ('08970B:Apocalypse - Magic of Skyrim.esp', 'Static Dome', 'Master'),
    ('0142F8:KataPUMBSpellPack.esp', 'Static Touch (Rank V)', 'Master'),
    ('047E25:Apocalypse - Magic of Skyrim.esp', 'Talons of Vyn', 'Master'),
    ('03C530:Apocalypse - Magic of Skyrim.esp', 'Thrumming Stone', 'Master'),
    ('047345:Apocalypse - Magic of Skyrim.esp', 'Volcano', 'Master'),
    ('01EC53:Enderal - Forgotten Stories.esm', 'Blizzard (Mystical)', 'Mystical'),
    ('01EC50:Enderal - Forgotten Stories.esm', 'Cannonade (Mystical)', 'Mystical'),
    ('01EC54:Enderal - Forgotten Stories.esm', 'Thunderclap (Mystical)', 'Mystical'),
]


def read(p):
    return open(p, encoding='utf-8', newline='').read()


def index(*folders):
    out = {}
    for folder in folders:
        for p in glob.glob(os.path.join(folder, '*.yaml')):
            t = read(p)
            m = re.search(r'^FormKey: (.+?)\r?$', t, re.M)
            if m:
                out[m.group(1)] = t
    return out


TREES = [('base', 'Skyrim'), ('base', 'EnderalFS'), ('mods', 'EGO', 'esp'), ('mods', 'KataPUMB'), ('mods', 'KataEGOPatch'),
         ('mods', 'Apocalypse')]
books = index(*(os.path.join(REF, *p, 'Books') for p in TREES), os.path.join(ESP, 'Books'))
spells = index(*(os.path.join(REF, *p, 'Spells') for p in TREES), os.path.join(ESP, 'Spells'))

assert len({fk for fk, _, _ in TOMES}) == len(TOMES) == 92
for fk, name, tier in TOMES:
    b = books[fk]
    sp = re.search(r'^\s+Spell: (.+?)\r?$', b, re.M) or \
        re.search(r'Name: spellToTeach\r?\n\s+Object: (.+?)\r?$', b, re.M)        # a Mystical tome's script property
    if tier == 'Mystical':
        assert re.search(r'Name: sSchool\r?\n\s+Data: Destruction\r?$', b, re.M), name
    s = spells[sp.group(1)]
    got = re.search(r"^Name:\r?\n(?:  .*\r?\n)*?\s+(?:Value|String): '?(.+?)'?\r?$", s, re.M).group(1)
    assert got == name, (fk, got, name)
    if tier != 'Mystical':
        perk = re.search(r'^HalfCostPerk: ([0-9A-F]{6}):Skyrim\.esm\r?$', s, re.M).group(1)
        assert ELEM_PERKS.get(perk) == tier, (name, perk, tier)

assert all(ENEMY_ONLY[fk] == n for fk, n, _ in TOMES if fk in ENEMY_ONLY) and len(ENEMY_ONLY) == 4
SOLD = [row for row in TOMES if row[0] not in ENEMY_ONLY]
# Curator (same day, all five merchants): a Novice/Apprentice spell only if it is a rank of a line that reaches a Master
# rank (in TOMES, the enemy-only Masters included). Out: Flame Bite, Grounding and Ice Breath I-II (they stop at Expert
# VI; still sold elsewhere).
MASTER_LINES = {n.split(' (Rank ')[0] for _, n, tier in TOMES if tier == 'Master' and '(Rank ' in n}
low_out = [n for _, n, tier in SOLD if tier in ('Novice', 'Apprentice') and n.split(' (Rank ')[0] not in MASTER_LINES]
assert sorted(low_out) == sorted(f'{s} (Rank {r})' for s in ('Flame Bite', 'Grounding', 'Ice Breath') for r in ('I', 'II')), low_out
SOLD = [row for row in SOLD if row[1] not in low_out]
NL = '\n'
lv = (f'FormKey: {TORIUS_LIST}{NL}EditorID: ZP_Torius_ElementalismTomes{NL}Flags:{NL}'
      f'- CalculateFromAllLevelsLessThanOrEqualPlayer{NL}- UseAll{NL}Entries:{NL}'
      + ''.join(f'- Data:{NL}    Level: {LEVEL[tier]}{NL}    Reference: {fk}{NL}    Count: 1{NL}' for fk, _, tier in SOLD))
with open(os.path.join(LI, f'ZP_Torius_ElementalismTomes - 000810_{ME}.yaml'), 'w', encoding='utf-8', newline='') as f:
    f.write(lv)

hook = glob.glob(os.path.join(REF, 'mods', 'TriumvirateEnderalPatch', 'LeveledItems',
                              '* - 0302FE_Enderal - Forgotten Stories.esm.yaml'))
assert len(hook) == 1, hook
t = read(hook[0]).replace('\r\n', NL)
refs = re.findall(r'Reference: (.+)', t)
assert TORIUS_LIST not in refs and len(refs) == 26, len(refs)
# Curator (2026-12-05): Torius' Triumvirate tomes always in stock. The hook holds Triumvirate's per-school bundles; the
# Expert/Master ones (_075_/_100_) carry ChanceNone 1 (= 100%: as records they never stock), so each bundle on the hook is
# replaced by the tomes in it, read from the bundle's load-order winner (Prophecy's copy where Prophecy takes its granted
# tomes out, else Triumvirate's Enderal conversion). The hook is UseAll: every tome is then always there. Levels: 1,
# Master bundles (_100_) 15 as on Torius' own list. tools/24 still takes other merchants' exclusive tomes out of it.
TVR_TREES = [os.path.join(ROOT, 'src', 'Prophecy', 'ProphecyESP', 'LeveledItems'),
             os.path.join(REF, 'mods', 'TriumvirateEnderalPatch', 'LeveledItems')]
TVR_BOOKS = os.path.join(REF, 'mods', 'Triumvirate', 'Books')
flat, seen = [], set()


def flatten(ref, level=1):
    """The tomes a bundle (nested bundles included) holds, each with its level."""
    hexid, plugin = ref.split(':', 1)
    assert plugin == 'Triumvirate - Mage Archetypes.esp', ref
    src = next((h for d in TVR_TREES for h in glob.glob(os.path.join(d, f'* - {hexid}_{plugin}.yaml'))), None)
    if src is None:                                  # an item: a tome, or one of the staves the hook sells as they are
        assert glob.glob(os.path.join(REF, 'mods', 'Triumvirate', '*', f'* - {hexid}_{plugin}.yaml')), ref
        if ref not in seen:
            seen.add(ref)
            flat.append((ref, level))
        return
    if '_100_' in os.path.basename(src):
        level = 15
    for sub in re.findall(r'Reference: (.+?)\r?$', read(src), re.M):
        flatten(sub, level)


for ref in refs:
    flatten(ref)
t = t[:t.index('Entries:')] + f'Entries:{NL}' + ''.join(
    f'- Data:{NL}    Level: {lv}{NL}    Reference: {tm}{NL}    Count: 1{NL}' for tm, lv in flat + [(TORIUS_LIST, 1)])
with open(os.path.join(LI, os.path.basename(hook[0])), 'w', encoding='utf-8', newline='') as f:
    f.write(t)
tiers = collections.Counter(x[2] for x in SOLD)
print(f'ZP_Torius_ElementalismTomes: {len(SOLD)} tomes {dict(tiers)}; 0302FE: 26 Triumvirate bundles flattened to {len(flat)} tomes + it')
