#!/usr/bin/env python3
"""Gabrielle Emberlord (Emberlord and Fireflash, Ark) sells Mentalism, Sunwright's and Torius' shape (curator, 2026-12-05).

Every Master Mentalism spell players can get, the lower ranks of those lines, her other Mentalism tomes from Adept up,
and a Novice/Apprentice spell only if its line reaches a Master rank (curator: "no novice/apprentice unless they have
master rank": Divine Shield I-II stay, Candlelight, Magelight, Essence Gift, Detect Dead/Life go). Master Mentalism is
hers alone (tools/24); no quest lock, the Master tier opens at Level 15 as on the trader lists. Mystical tomes only if
Mentalism. Mark and Return stay in her chest (she is their only merchant), and so do the xxOpenSpells books (Ondusi's
Key). Equilibrium I-III have no half-cost perk (no tier) and stay.

  ZP_Gabrielle_MentalismTomes 000811 (new, UseAll + CalculateFromAllLevelsLessThanOrEqualPlayer): TOMES below.
    Novice-Expert and untiered at Level 1, Master 15, Mystical 20.
  GabrielleFunkenfrst_CustomMerchandise 0302D5 (this plugin's since tools/16): its 17 Apocalypse Expert Elementalism and
    Light Magic tomes out (they stay at Sunwright and in loot), 000811 in.
Kata Fixes' tools/01 takes the shared trader lists A-D, EGO's Mystical list and the Emberlord patch's five sell-all
lists out of her chest 102AD5; Kata Fixes' script stops injecting Fire, Frost and Shock Shield V and Lightborn Recital
III (;ZP-REMOVE), which reached merchants and loot only that way.

New to her: Fire and Frost Shield V (Kata Magic Package), Triumvirate's Chase the Horizon and Sacred Hearth (were
Torius') and Night Gate (was Sister Envy's), Apocalypse's Eventuality Grimoire, Milestones and Thaumaturgic Maelstrom
(were loot). TOMES came from the website importer's trace (2026-12-05); each row's spell name, school (Alteration
half-cost perk = Mentalism) and tier are asserted against the winning records here.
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
GABRIELLE_LIST = f'000811:{ME}'
LEVEL = {'Novice': 1, 'Apprentice': 1, 'Adept': 1, 'Expert': 1, 'Master': 15, 'Mystical': 20, '': 1}
MENT_PERKS = {'0F2CA6': 'Novice', '0C44B7': 'Apprentice', '0C44B8': 'Adept', '0C44B9': 'Expert', '0C44BA': 'Master'}

# tome FormKey, spell name, tier, school
TOMES = [
    ('04DF91:Skyrim.esm', 'Divine Shield (Rank I)', 'Novice', 'Mentalism'),
    ('00570D:KataPUMB_SpellPackage.esp', 'Fire Shield (Rank I)', 'Novice', 'Mentalism'),
    ('005713:KataPUMB_SpellPackage.esp', 'Frost Shield (Rank I)', 'Novice', 'Mentalism'),
    ('005714:KataPUMB_SpellPackage.esp', 'Shock Shield (Rank I)', 'Novice', 'Mentalism'),
    ('085662:Skyrim.esm', 'Spell Ward (Rank I)', 'Novice', 'Mentalism'),
    ('085661:Skyrim.esm', 'Divine Shield (Rank II)', 'Apprentice', 'Mentalism'),
    ('0061A6:KataPUMBSpellPack.esp', 'Empower Magic (Rank I)', 'Apprentice', 'Mentalism'),
    ('00570E:KataPUMB_SpellPackage.esp', 'Fire Shield (Rank II)', 'Apprentice', 'Mentalism'),
    ('005715:KataPUMB_SpellPackage.esp', 'Frost Shield (Rank II)', 'Apprentice', 'Mentalism'),
    ('0061AA:KataPUMBSpellPack.esp', 'Petrifying Touch (Rank I)', 'Apprentice', 'Mentalism'),
    ('005716:KataPUMB_SpellPackage.esp', 'Shock Shield (Rank II)', 'Apprentice', 'Mentalism'),
    ('085663:Skyrim.esm', 'Spell Ward (Rank II)', 'Apprentice', 'Mentalism'),
    ('0061AC:KataPUMBSpellPack.esp', 'Blink (Rank I)', 'Adept', 'Mentalism'),
    ('044E6B:Skyrim.esm', 'Candlelight (Rank IV)', 'Adept', 'Mentalism'),
    ('0F768F:Skyrim.esm', 'Divine Shield (Rank III)', 'Adept', 'Mentalism'),
    ('0061B0:KataPUMBSpellPack.esp', 'Empower Magic (Rank II)', 'Adept', 'Mentalism'),
    ('01FEBC:Enderal - Forgotten Stories.esm', 'Essence Gift (Rank III)', 'Adept', 'Mentalism'),
    ('00570F:KataPUMB_SpellPackage.esp', 'Fire Shield (Rank III)', 'Adept', 'Mentalism'),
    ('005718:KataPUMB_SpellPackage.esp', 'Frost Shield (Rank III)', 'Adept', 'Mentalism'),
    ('001E42:Enderal SE - Gameplay Overhaul.esp', 'Magelight (Rank IV)', 'Adept', 'Mentalism'),
    ('0061B3:KataPUMBSpellPack.esp', 'Petrifying Touch (Rank II)', 'Adept', 'Mentalism'),
    ('13572B:Skyrim.esm', 'Protection from Magic (Rank I)', 'Adept', 'Mentalism'),
    ('002233:KataPUMB_SpellPackage.esp', 'Recital of Mana (Rank I)', 'Adept', 'Mentalism'),
    ('001E3D:Enderal SE - Gameplay Overhaul.esp', 'Safe Fall', 'Adept', 'Mentalism'),
    ('01EFCD:Enderal - Forgotten Stories.esm', "Saldrin's Touch", 'Adept', 'Mentalism'),
    ('00571A:KataPUMB_SpellPackage.esp', 'Shock Shield (Rank III)', 'Adept', 'Mentalism'),
    ('01EFD6:Enderal - Forgotten Stories.esm', 'Spectral Chest (Rank II)', 'Adept', 'Mentalism'),
    ('12E17A:Skyrim.esm', 'Spell Ward (Rank III)', 'Adept', 'Mentalism'),
    ('008401:Enderal SE - Gameplay Overhaul.esp', 'Stable Spellwork (Rank I)', 'Adept', 'Mentalism'),
    ('1377A2:Skyrim.esm', 'Telekinesis (Rank I)', 'Adept', 'Mentalism'),
    ('0F7694:Skyrim.esm', 'Water Breathing (Rank II)', 'Adept', 'Mentalism'),
    ('001CE2:Enderal SE - Gameplay Overhaul.esp', 'Waterwalking', 'Adept', 'Mentalism'),
    ('0061BA:KataPUMBSpellPack.esp', 'Blink (Rank II)', 'Expert', 'Mentalism'),
    ('0F769B:Skyrim.esm', 'Divine Shield (Rank IV)', 'Expert', 'Mentalism'),
    ('0F7698:Skyrim.esm', 'Divine Shield (Rank V)', 'Expert', 'Mentalism'),
    ('0061C1:KataPUMBSpellPack.esp', 'Empower Magic (Rank III)', 'Expert', 'Mentalism'),
    ('01FEBD:Enderal - Forgotten Stories.esm', 'Essence Gift (Rank IV)', 'Expert', 'Mentalism'),
    ('005711:KataPUMB_SpellPackage.esp', 'Fire Shield (Rank IV)', 'Expert', 'Mentalism'),
    ('005717:KataPUMB_SpellPackage.esp', 'Frost Shield (Rank IV)', 'Expert', 'Mentalism'),
    ('001EAE:Enderal SE - Gameplay Overhaul.esp', 'Kinetic Blast', 'Expert', 'Mentalism'),
    ('1377A5:Skyrim.esm', 'Paralyze (Rank I)', 'Expert', 'Mentalism'),
    ('0061C2:KataPUMBSpellPack.esp', 'Petrifying Touch (Rank III)', 'Expert', 'Mentalism'),
    ('13572A:Skyrim.esm', 'Protection from Magic (Rank II)', 'Expert', 'Mentalism'),
    ('00571B:KataPUMB_SpellPackage.esp', 'Shock Shield (Rank IV)', 'Expert', 'Mentalism'),
    ('01EFD7:Enderal - Forgotten Stories.esm', 'Spectral Chest (Rank III)', 'Expert', 'Mentalism'),
    ('12E17B:Skyrim.esm', 'Spell Ward (Rank IV)', 'Expert', 'Mentalism'),
    ('12E17C:Skyrim.esm', 'Spell Ward (Rank V)', 'Expert', 'Mentalism'),
    ('008402:Enderal SE - Gameplay Overhaul.esp', 'Stable Spellwork (Rank II)', 'Expert', 'Mentalism'),
    ('00C098:KataPUMB_SpellPackage.esp', 'Telekinesis (Rank II)', 'Expert', 'Mentalism'),
    ('008404:Enderal SE - Gameplay Overhaul.esp', 'Water Breathing (Rank III)', 'Expert', 'Mentalism'),
    ('0061CB:KataPUMBSpellPack.esp', 'Blink (Rank III)', 'Master', 'Mentalism'),
    ('41EC7F:Triumvirate - Mage Archetypes.esp', 'Chase the Horizon', 'Master', 'Mentalism'),
    ('0F7696:Skyrim.esm', 'Divine Shield (Rank VI)', 'Master', 'Mentalism'),
    ('0061D0:KataPUMBSpellPack.esp', 'Empower Magic (Rank IV)', 'Master', 'Mentalism'),
    ('03C52F:Apocalypse - Magic of Skyrim.esp', 'Eventuality Grimoire', 'Master', 'Mentalism'),
    ('005712:KataPUMB_SpellPackage.esp', 'Fire Shield (Rank V)', 'Master', 'Mentalism'),
    ('005719:KataPUMB_SpellPackage.esp', 'Frost Shield (Rank V)', 'Master', 'Mentalism'),
    ('002230:KataPUMB_SpellPackage.esp', 'Lightborn Recital (Rank III)', 'Master', 'Mentalism'),
    ('03C52E:Apocalypse - Magic of Skyrim.esp', 'Milestones', 'Master', 'Mentalism'),
    ('419B1F:Triumvirate - Mage Archetypes.esp', 'Night Gate', 'Master', 'Mentalism'),
    ('1377A7:Skyrim.esm', 'Paralyze (Rank II)', 'Master', 'Mentalism'),
    ('0061D1:KataPUMBSpellPack.esp', 'Petrifying Touch (Rank IV)', 'Master', 'Mentalism'),
    ('135729:Skyrim.esm', 'Protection from Magic (Rank III)', 'Master', 'Mentalism'),
    ('414A0E:Triumvirate - Mage Archetypes.esp', 'Sacred Hearth', 'Master', 'Mentalism'),
    ('00571C:KataPUMB_SpellPackage.esp', 'Shock Shield (Rank V)', 'Master', 'Mentalism'),
    ('046232:Skyrim.esm', 'Spell Ward (Rank VI)', 'Master', 'Mentalism'),
    ('008403:Enderal SE - Gameplay Overhaul.esp', 'Stable Spellwork (Rank III)', 'Master', 'Mentalism'),
    ('03C52C:Apocalypse - Magic of Skyrim.esp', 'Telekinesis (Rank III)', 'Master', 'Mentalism'),
    ('089705:Apocalypse - Magic of Skyrim.esp', 'Thaumaturgic Maelstrom', 'Master', 'Mentalism'),
    ('01EC52:Enderal - Forgotten Stories.esm', 'Acceleration (Mystical)', 'Mystical', 'Mentalism'),
    ('001DF9:Enderal SE - Gameplay Overhaul.esp', 'Kinetic Nova (Mystical)', 'Mystical', 'Mentalism'),
    ('00080F:EGO - KataPUMB Spell Package.esp', 'Lightborn Recital (Mystical)', 'Mystical', 'Mentalism'),
    ('0F7692:Skyrim.esm', 'Equilibrium (Rank I)', '', 'Mentalism'),
    ('0F7691:Skyrim.esm', 'Equilibrium (Rank II)', '', 'Mentalism'),
    ('0F7690:Skyrim.esm', 'Equilibrium (Rank III)', '', 'Mentalism'),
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

assert len({fk for fk, *_ in TOMES}) == len(TOMES) == 75
for fk, name, tier, school in TOMES:
    b = books[fk]
    sp = re.search(r'^\s+Spell: (.+?)\r?$', b, re.M) or \
        re.search(r'Name: spellToTeach\r?\n\s+Object: (.+?)\r?$', b, re.M)        # a Mystical tome's script property
    s = spells[sp.group(1)]
    got = re.search(r"^Name:\r?\n(?:  .*\r?\n)*?\s+(?:Value|String): '?(.+?)'?\r?$", s, re.M).group(1)
    assert got == name, (fk, got, name)
    if tier == 'Mystical':
        assert re.search(r'Name: sSchool\r?\n\s+Data: Alteration\r?$', b, re.M), name
    elif tier:
        perk = re.search(r'^HalfCostPerk: ([0-9A-F]{6}):Skyrim\.esm\r?$', s, re.M).group(1)
        assert MENT_PERKS.get(perk) == tier, (name, perk, tier)

NL = '\n'
lv = (f'FormKey: {GABRIELLE_LIST}{NL}EditorID: ZP_Gabrielle_MentalismTomes{NL}Flags:{NL}'
      f'- CalculateFromAllLevelsLessThanOrEqualPlayer{NL}- UseAll{NL}Entries:{NL}'
      + ''.join(f'- Data:{NL}    Level: {LEVEL[tier]}{NL}    Reference: {fk}{NL}    Count: 1{NL}' for fk, _, tier, _ in TOMES))
with open(os.path.join(LI, f'ZP_Gabrielle_MentalismTomes - 000811_{ME}.yaml'), 'w', encoding='utf-8', newline='') as f:
    f.write(lv)

# Her hook (tools/16's output): every entry out, her list in. Asserted to be the 17 Apocalypse tomes and no Mentalism.
hook = glob.glob(os.path.join(LI, '* - 0302D5_Enderal - Forgotten Stories.esm.yaml'))
assert len(hook) == 1, 'rerun tools/16 first'
t = read(hook[0])
nl = '\r\n' if '\r\n' in t else NL
refs = re.findall(r'Reference: (.+?)\r?$', t, re.M)
if refs != [GABRIELLE_LIST]:
    assert len(refs) == 17 and all(r.endswith(':Apocalypse - Magic of Skyrim.esp') for r in refs), refs
    assert not set(refs) & {fk for fk, *_ in TOMES}
    head = t[:t.index('Entries:')]
    t = head + f'Entries:{nl}- Data:{nl}    Level: 1{nl}    Reference: {GABRIELLE_LIST}{nl}    Count: 1{nl}'
    with open(hook[0], 'w', encoding='utf-8', newline='') as f:
        f.write(t)
tiers = collections.Counter(x[2] or 'untiered' for x in TOMES)
print(f'ZP_Gabrielle_MentalismTomes: {len(TOMES)} tomes {dict(tiers)}; 0302D5: 17 Apocalypse tomes out, it in')
