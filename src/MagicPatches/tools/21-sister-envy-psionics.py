#!/usr/bin/env python3
"""Sister Envy (Strange Place, Rhalata) sells Psionics, Gabrielle's shape (curator, 2026-12-05).

Every Master Psionics spell players can get, the lower ranks of those lines, her other Psionics tomes from Adept up, and
a Novice/Apprentice spell only if its line reaches a Master rank (Create Illusion I-II, Mind Wrack I-II stay;
Clairvoyance, Night Eye, Silence I and the Mantras of Distraction/Concealment go: still sold elsewhere). Master Psionics
is hers alone (tools/24); no quest lock, the Master tier opens at Level 15. Triumvirate's bundles on her hook
SisterEnvy_CustomMerchandise 0302ED stay with her (curator's Torius rule: she is the only merchant for six
Triumvirate Shadow spells); tools/23 flattens them to their tomes so they are always in stock.

  ZP_SisterEnvy_PsionicsTomes 000812 (new, UseAll + CalculateFromAllLevelsLessThanOrEqualPlayer): TOMES below.
    Novice-Expert at Level 1, Master 15.
  _00E_Merchant_Rhalata_SisterEnvyContainer 01E893 (override, this plugin owns it): EGO's record (the winner) minus the
    seven tome lists she shared (trader A-C, EGO's Forbidden A-D, which the Shrouded Mages keep), plus 000802.
New to her: Kata Magic Package's Mind Wrack VII (its injection is ;ZP-REMOVEd in Kata Fixes), Triumvirate's Exodus (was
in the Sun Temple vault's Cleric Psionics stash) and Decrepify (was Aurora Leklerk's), Apocalypse's Create Illusion
II-V, Harrowing Dirge, Hidden Cobra, Last Word, Scream of Pain, Shroudwalk and Wyrd. TOMES came from the website
importer's trace (2026-12-05); each row's spell name, school (Illusion half-cost perk = Psionics) and tier are asserted.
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
ENVY_LIST = f'000812:{ME}'
LEVEL = {'Novice': 1, 'Apprentice': 1, 'Adept': 1, 'Expert': 1, 'Master': 15}
PSI_PERKS = {'0F2CA9': 'Novice', '0C44C3': 'Apprentice', '0C44C4': 'Adept', '0C44C5': 'Expert', '0C44C6': 'Master'}
CHEST_DROP = {'118209:Skyrim.esm', '11820A:Skyrim.esm', '1376C8:Skyrim.esm', '01E90D:Enderal - Forgotten Stories.esm',
              '001DFF:Enderal SE - Gameplay Overhaul.esp', '001E02:Enderal SE - Gameplay Overhaul.esp',
              '001E03:Enderal SE - Gameplay Overhaul.esp'}

# tome FormKey, spell name, tier
TOMES = [
    ('001CE5:Enderal SE - Gameplay Overhaul.esp', 'Create Illusion (Rank I)', 'Novice'),
    ('01FE1B:Enderal - Forgotten Stories.esm', 'Dreameater (Rank I)', 'Novice'),
    ('00A616:KataPUMB_SpellPackage.esp', 'Mind Wrack (Rank I)', 'Novice'),
    ('11A510:Skyrim.esm', 'Panic (Rank I)', 'Novice'),
    ('01E8CA:Enderal - Forgotten Stories.esm', 'Psychosis (Rank I)', 'Novice'),
    ('045DC2:Skyrim.esm', 'Soothe (Rank I)', 'Novice'),
    ('08970C:Apocalypse - Magic of Skyrim.esp', 'Create Illusion (Rank II)', 'Apprentice'),
    ('01FE1D:Enderal - Forgotten Stories.esm', 'Dreameater (Rank II)', 'Apprentice'),
    ('01FE1E:Enderal - Forgotten Stories.esm', 'Dreameater (Rank III)', 'Apprentice'),
    ('00A617:KataPUMB_SpellPackage.esp', 'Mind Wrack (Rank II)', 'Apprentice'),
    ('137455:Skyrim.esm', 'Panic (Rank II)', 'Apprentice'),
    ('01E8D9:Enderal - Forgotten Stories.esm', 'Psychosis (Rank II)', 'Apprentice'),
    ('01E8DA:Enderal - Forgotten Stories.esm', 'Psychosis (Rank III)', 'Apprentice'),
    ('13779D:Skyrim.esm', 'Soothe (Rank II)', 'Apprentice'),
    ('01E8F0:Enderal - Forgotten Stories.esm', 'Counter (Rank I)', 'Adept'),
    ('03E605:Apocalypse - Magic of Skyrim.esp', 'Create Illusion (Rank III)', 'Adept'),
    ('01FE1F:Enderal - Forgotten Stories.esm', 'Dreameater (Rank IV)', 'Adept'),
    ('0061DB:KataPUMBSpellPack.esp', 'Inspiring Aura (Rank I)', 'Adept'),
    ('00B34E:KataPUMB_SpellPackage.esp', 'Mantra of Pain (One Handed)', 'Adept'),
    ('00B34F:KataPUMB_SpellPackage.esp', 'Mantra of Pain (Two Handed)', 'Adept'),
    ('01EFDF:Enderal - Forgotten Stories.esm', 'Mesmerize', 'Adept'),
    ('00A619:KataPUMB_SpellPackage.esp', 'Mind Wrack (Rank III)', 'Adept'),
    ('00A618:KataPUMB_SpellPackage.esp', 'Mind Wrack (Rank IV)', 'Adept'),
    ('00087A:Enderal SE - Gameplay Overhaul.esp', 'Nightmare', 'Adept'),
    ('137457:Skyrim.esm', 'Panic (Rank III)', 'Adept'),
    ('01E8E2:Enderal - Forgotten Stories.esm', 'Psionic Push (Rank I)', 'Adept'),
    ('01E8DB:Enderal - Forgotten Stories.esm', 'Psychosis (Rank IV)', 'Adept'),
    ('419B27:Triumvirate - Mage Archetypes.esp', 'Reveal Secrets', 'Adept'),
    ('137795:Skyrim.esm', 'Silence (Rank II)', 'Adept'),
    ('13779E:Skyrim.esm', 'Soothe (Rank III)', 'Adept'),
    ('01E8F1:Enderal - Forgotten Stories.esm', 'Counter (Rank II)', 'Expert'),
    ('08970E:Apocalypse - Magic of Skyrim.esp', 'Create Illusion (Rank IV)', 'Expert'),
    ('01FE20:Enderal - Forgotten Stories.esm', 'Dreameater (Rank V)', 'Expert'),
    ('0061E1:KataPUMBSpellPack.esp', 'Inspiring Aura (Rank II)', 'Expert'),
    ('00B350:KataPUMB_SpellPackage.esp', 'Mantra of Concentration', 'Expert'),
    ('00B351:KataPUMB_SpellPackage.esp', 'Mantra of Resolve', 'Expert'),
    ('00A61B:KataPUMB_SpellPackage.esp', 'Mind Wrack (Rank V)', 'Expert'),
    ('00A623:KataPUMB_SpellPackage.esp', 'Mind Wrack (Rank VI)', 'Expert'),
    ('137458:Skyrim.esm', 'Panic (Rank IV)', 'Expert'),
    ('137459:Skyrim.esm', 'Panic (Rank V)', 'Expert'),
    ('001CE7:Enderal SE - Gameplay Overhaul.esp', 'Panic Rune', 'Expert'),
    ('0061E2:KataPUMBSpellPack.esp', 'Phase Retreat (Rank I)', 'Expert'),
    ('419B28:Triumvirate - Mage Archetypes.esp', 'Possession', 'Expert'),
    ('01E8E3:Enderal - Forgotten Stories.esm', 'Psionic Push (Rank II)', 'Expert'),
    ('01E8DC:Enderal - Forgotten Stories.esm', 'Psychosis (Rank V)', 'Expert'),
    ('13779F:Skyrim.esm', 'Soothe (Rank IV)', 'Expert'),
    ('1377A0:Skyrim.esm', 'Soothe (Rank V)', 'Expert'),
    ('001CE6:Enderal SE - Gameplay Overhaul.esp', 'Soothing Rune', 'Expert'),
    ('01E8F2:Enderal - Forgotten Stories.esm', 'Counter (Rank III)', 'Master'),
    ('03E612:Apocalypse - Magic of Skyrim.esp', 'Create Illusion (Rank V)', 'Master'),
    ('419B5C:Triumvirate - Mage Archetypes.esp', 'Decrepify', 'Master'),
    ('01FE21:Enderal - Forgotten Stories.esm', 'Dreameater (Rank VI)', 'Master'),
    ('41EC7A:Triumvirate - Mage Archetypes.esp', 'Exodus', 'Master'),
    ('03E613:Apocalypse - Magic of Skyrim.esp', 'Harrowing Dirge', 'Master'),
    ('047341:Apocalypse - Magic of Skyrim.esp', 'Hidden Cobra', 'Master'),
    ('0061E8:KataPUMBSpellPack.esp', 'Inspiring Aura (Rank III)', 'Master'),
    ('03E616:Apocalypse - Magic of Skyrim.esp', 'Last Word', 'Master'),
    ('00A627:KataPUMB_SpellPackage.esp', 'Mind Wrack (Rank VII)', 'Master'),
    ('13745A:Skyrim.esm', 'Panic (Rank VI)', 'Master'),
    ('0061E9:KataPUMBSpellPack.esp', 'Phase Retreat (Rank II)', 'Master'),
    ('01E8E4:Enderal - Forgotten Stories.esm', 'Psionic Push (Rank III)', 'Master'),
    ('01E8DD:Enderal - Forgotten Stories.esm', 'Psychosis (Rank VI)', 'Master'),
    ('03E614:Apocalypse - Magic of Skyrim.esp', 'Scream of Pain', 'Master'),
    ('03E615:Apocalypse - Magic of Skyrim.esp', 'Shroudwalk', 'Master'),
    ('1377A1:Skyrim.esm', 'Soothe (Rank VI)', 'Master'),
    ('05E225:Apocalypse - Magic of Skyrim.esp', 'Wyrd', 'Master'),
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


TREES = [('base', 'Skyrim'), ('base', 'EnderalFS'), ('mods', 'EGO', 'esp'), ('mods', 'KataPUMB'),
         ('mods', 'KataPUMB_SpellPackage'), ('mods', 'KataEGOPatch'), ('mods', 'Apocalypse'), ('mods', 'Triumvirate')]
books = index(*(os.path.join(REF, *p, 'Books') for p in TREES), os.path.join(ESP, 'Books'))
spells = index(*(os.path.join(REF, *p, 'Spells') for p in TREES), os.path.join(ESP, 'Spells'))

assert len({fk for fk, *_ in TOMES}) == len(TOMES) == 66
for fk, name, tier in TOMES:
    s = spells[re.search(r'^\s+Spell: (.+?)\r?$', books[fk], re.M).group(1)]
    got = re.search(r"^Name:\r?\n(?:  .*\r?\n)*?\s+(?:Value|String): '?(.+?)'?\r?$", s, re.M).group(1)
    assert got == name, (fk, got, name)
    perk = re.search(r'^HalfCostPerk: ([0-9A-F]{6}):Skyrim\.esm\r?$', s, re.M).group(1)
    assert PSI_PERKS.get(perk) == tier, (name, perk, tier)

NL = '\n'
lv = (f'FormKey: {ENVY_LIST}{NL}EditorID: ZP_SisterEnvy_PsionicsTomes{NL}Flags:{NL}'
      f'- CalculateFromAllLevelsLessThanOrEqualPlayer{NL}- UseAll{NL}Entries:{NL}'
      + ''.join(f'- Data:{NL}    Level: {LEVEL[tier]}{NL}    Reference: {fk}{NL}    Count: 1{NL}' for fk, _, tier in TOMES))
with open(os.path.join(LI, f'ZP_SisterEnvy_PsionicsTomes - 000812_{ME}.yaml'), 'w', encoding='utf-8', newline='') as f:
    f.write(lv)

# Her chest: EGO's record (the load-order winner) minus the shared tome lists, plus hers.
src = glob.glob(os.path.join(REF, 'mods', 'EGO', 'esp', 'Containers', '* - 01E893_Enderal - Forgotten Stories.esm.yaml'))
assert len(src) == 1, src
t = read(src[0])
nl = '\r\n' if '\r\n' in t else NL
ITEM = re.compile(r'^- Item:\r?\n    Item: (.+?)\r?\n(?:    Count: .*\r?\n)?', re.M)
before = [m.group(1) for m in ITEM.finditer(t)]
gone = [m for m in ITEM.finditer(t) if m.group(1) in CHEST_DROP]
assert len(gone) == len(CHEST_DROP) and ENVY_LIST not in before, [m.group(1) for m in gone]
last = list(ITEM.finditer(t))[-1]
add = f'- Item:{nl}    Item: {ENVY_LIST}{nl}    Count: 1{nl}'
t = t[:last.end()] + add + t[last.end():]
for m in reversed(gone):
    t = t[:m.start()] + t[m.end():]
after = [m.group(1) for m in ITEM.finditer(t)]
assert len(after) == len(before) - len(CHEST_DROP) + 1 and '0302ED:Enderal - Forgotten Stories.esm' in after
os.makedirs(os.path.join(ESP, 'Containers'), exist_ok=True)
with open(os.path.join(ESP, 'Containers', os.path.basename(src[0])), 'w', encoding='utf-8', newline='') as f:
    f.write(t)
tiers = collections.Counter(x[2] for x in TOMES)
print(f'ZP_SisterEnvy_PsionicsTomes: {len(TOMES)} tomes {dict(tiers)}; chest 01E893: {len(before)} - 7 lists + it')
