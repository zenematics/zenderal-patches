#!/usr/bin/env python3
"""Summons come from Kata's Spell Package, not its Magic Package (curator, 2026-12-05).

Until now players got the Magic Package's summons (Lost One I-VI, Spirit I-VIII, Wood Elemental; injected by its
script) while the Spell Package's own Lost One and Spirit lines sat unused: EGO's Kata patch distributes only its four
"Ghostly" summons. The Magic Package injections are cut in Kata Fixes' script (;ZP-REMOVE). This step:

  1. Distributes the Spell Package's Lost One I-VI and Spirit III-IX tomes the way EGO distributes the Ghostly ones:
     EGO's Forbidden trader lists (Sister Envy, the Shrouded Mages; Entropy is forbidden magic) and the loot lists,
     by tier: Novice/Apprentice -> A, Adept -> B, Expert -> C, Master -> D (EGO's own split of those lists).
     Forbidden A-C use level 1, D level 15; loot entries level 1 (as EGO's Ghostly entries).
  2. Moves the six Spirit summons from Psionics to Entropy, as EGO did for the Ghostly ones and step 11 does for
     Apocalypse: spell half-cost perk Illusion<tier> -> Conjuration<tier>, effect MagicSkill Illusion -> Conjuration
     and MagicSchoolIllusion -> MagicSchoolConjuration keyword, tome mesh Illusion -> Conjuration (art is already 02FBB6).
  3. Gives the spells their tomes' ranks: Kata numbered spells and tomes differently (two "Lost One (Rank II)"s,
     Pus Beetle "Rank II" from a "Rank III" tome). Spirit Lion is Rank V (its tome said IV, like Leopard's).
     Spirit I, II and VII are EGO's Ghostly Horse, Spider and Vatyr, left as EGO named them.
  4. Puts the costs on EGO's summon ladder (curator): Kata's own ran 75-230 (Lost One I at Novice cost 75). EGO's and
     Enderal's summons by tier: Apprentice ~70 (Ghostly Horse 65, Spider 70, Ghostly Wolf 70, Ancestor 84), Adept
     ~110-120 (Ghostly Black Bear 110, Panda 112, Elementals I 118-131), Expert ~165-190 (Elemental Wolf 150, Ghostly
     Vatyr 185, Oorbaya I 190), Master ~260 (Oorbaya II); no native Novice summon (Magic Package Horse was 40). Costs
     climb by rank within a tier (COST). EGO's Ghostly summons are not touched. Durations stay Kata's 180 s.
  5. Gives the six Lost One effects the MinimumSkillLevel of their tier (0/0/25/50/75/100). Kata has 100 on all six, so
     the game showed even Rank I as a Master spell.
  6. Lost One III (Apprentice) enters loot list A at level 5, like the Apprentice Apocalypse sublists there, not 1: the
     list feeds the backpack loot in Jespar's camp chest, so a level 1 character could get it (2027-01-01).
Summon Demon I-V stays out (curator).

Sources: the load-order winner in reference/mods/KataEGOPatch (if EGO's Kata patch overrides it) else KataPUMB; the
loot lists are this plugin's (04, then 16). Runs after 17: 02 -> 03 -> 11 -> 14, 04, 08, 16, 17, then 18.
"""
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
REF = os.path.join(ROOT, 'reference', 'mods')
ESP = os.path.join(ROOT, 'src', 'MagicPatches', 'MagicPatchesESP')
KSP = 'KataPUMBSpellPack.esp'
EGO = 'Enderal SE - Gameplay Overhaul.esp'
FS = 'Enderal - Forgotten Stories.esm'

ILL_TO_CONJ = {'0F2CA9': '0F2CA7', '0C44C3': '0C44BB', '0C44C4': '0C44BC', '0C44C5': '0C44BD', '0C44C6': '0C44BE'}
TIER_OF_PERK = {'0F2CA7': 'Novice', '0C44BB': 'Apprentice', '0C44BC': 'Adept', '0C44BD': 'Expert', '0C44BE': 'Master'}
LIST_OF_TIER = {'Novice': 'A', 'Apprentice': 'A', 'Adept': 'B', 'Expert': 'C', 'Master': 'D'}
FORBIDDEN = {'A': (f'01E90D:{FS}', 1), 'B': (f'001DFF:{EGO}', 1), 'C': (f'001E02:{EGO}', 1), 'D': (f'001E03:{EGO}', 15)}
LOOT = {'A': '13798C', 'B': '13798D', 'C': '1447A2', 'D': '1447A3'}

# spell hex, tome hex, spell name now -> spell name wanted, tome name fix (old, new) or None, Psionics -> Entropy?
SUMMONS = [
    ('002E78', '00616A', "Summon Lost One (Rank I): Warrior", None, None, False),
    ('002E7A', '00616B', "Summon Lost One (Rank II): Archer", None, None, False),
    ('002E7C', '006170', "Summon Lost One (Rank II): Mage", "Summon Lost One (Rank III): Mage", None, False),
    ('002E7E', '006174', "Summon Lost One (Rank III): Knight", "Summon Lost One (Rank IV): Knight", None, False),
    ('002E80', '00617F', "Summon Lost One (Rank IV): Lich", "Summon Lost One (Rank V): Lich", None, False),
    ('002E82', '006187', "Summon Lost One (Rank V): Grotesque", "Summon Lost One (Rank VI): Grotesque", None, False),
    ('002E88', '006171', "Summon Spirit (Rank II): Pus Beetle", "Summon Spirit (Rank III): Pus Beetle", None, True),
    ('002E8A', '006175', "Summon Spirit (Rank III): Leopard", "Summon Spirit (Rank IV): Leopard", None, True),
    ('002E8C', '006176', "Summon Spirit (Rank III): Lion", "Summon Spirit (Rank V): Lion",
     ('Summon Spirit (Rank IV) Lion', 'Summon Spirit (Rank V) Lion'), True),
    ('002E8E', '006180', "Summon Spirit (Rank IV): Troll", "Summon Spirit (Rank VI): Troll", None, True),
    ('002E92', '006188', "Summon Spirit (Rank V): Mammoth", "Summon Spirit (Rank VIII): Mammoth", None, True),
    ('002E94', '006189', "Summon Spirit (Rank VI): Colossus", "Summon Spirit (Rank IX): Colossus", None, True),
]

# spell hex -> BaseCost (Kata's in the comment)
COST = {'002E78': 40,  '002E7A': 45,  '002E7C': 75,  '002E7E': 115, '002E80': 175, '002E82': 260,   # 75 75 88 110 180 230
        '002E88': 75,  '002E8A': 110, '002E8C': 120, '002E8E': 165, '002E92': 240, '002E94': 270}  # 79 96 106 118 168 210

SKILL_OF_TIER = {'Novice': 0, 'Apprentice': 25, 'Adept': 50, 'Expert': 75, 'Master': 100}
LOST_ONES = {'002E78', '002E7A', '002E7C', '002E7E', '002E80', '002E82'}
LOOT_LEVEL = {f'006170:{KSP}': 5}  # every other tome: level 1

ENTRY = re.compile(r'^- Data:\r?\n(?:  +.*\r?\n)+', re.M)


def read(p):
    return open(p, encoding='utf-8', newline='').read()


def write(folder, src, t):
    p = os.path.join(ESP, folder, os.path.basename(src))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(t)


def winner(folder, hexid, plugin=KSP):
    """EGO's Kata patch's copy if it overrides the record, else the Spell Package's own."""
    for tree in ('KataEGOPatch', 'KataPUMB'):
        hits = glob.glob(os.path.join(REF, tree, folder, f'* - {hexid}_{plugin}.yaml'))
        if hits:
            return hits[0]
    raise SystemExit(f'{folder}/{hexid}:{plugin} not in reference')


def sub1(pattern, repl, text, what):
    text, n = re.subn(pattern, repl, text, flags=re.M)
    assert n == 1, (what, pattern, n)
    return text


def q(s):
    return f"'{s}'" if ':' in s else s


add = {k: [] for k in 'ABCD'}
for sp, tome, now, want, tome_fix, reschool in SUMMONS:
    p = winner('Spells', sp)
    t = read(p)
    if want:
        t = sub1(rf'^(  Value: ){re.escape(q(now))}(?=\r?$)', r'\g<1>' + q(want).replace('\\', r'\\'), t, sp)
    perk = re.search(r'^HalfCostPerk: ([0-9A-F]{6}):Skyrim\.esm\r?$', t, re.M).group(1)
    if reschool:
        assert perk in ILL_TO_CONJ, (sp, perk)
        perk = ILL_TO_CONJ[perk]
        t = sub1(r'^HalfCostPerk: [0-9A-F]{6}(?=:Skyrim\.esm\r?$)', f'HalfCostPerk: {perk}', t, sp)
        eff = re.search(r'^- BaseEffect: ([0-9A-F]{6}):' + re.escape(KSP), t, re.M).group(1)
        m = winner('MagicEffects', eff)
        mt = read(m)
        mt = sub1(r'^MagicSkill: Illusion(?=\r?$)', 'MagicSkill: Conjuration', mt, eff)
        mt = sub1(r'^- 1076F2:Skyrim\.esm(?=\r?$)', '- 1076F4:Skyrim.esm', mt, eff)
        write('MagicEffects', m, mt)
    t = sub1(r'^BaseCost: \d+(?=\r?$)', f'BaseCost: {COST[sp]}', t, sp)
    assert re.search(r'^- ManualCostCalc\r?$', t, re.M), sp
    write('Spells', p, t)
    tier = TIER_OF_PERK[perk]
    if sp in LOST_ONES:
        eff = re.search(r'^- BaseEffect: ([0-9A-F]{6}):' + re.escape(KSP), t, re.M).group(1)
        m = winner('MagicEffects', eff)
        # Spriggit leaves a 0 out of the YAML
        skill = SKILL_OF_TIER[tier]
        write('MagicEffects', m, sub1(r'^MinimumSkillLevel: 100\r?\n', f'MinimumSkillLevel: {skill}\r\n' if skill else '',
                                      read(m), eff))
    b = winner('Books', tome)
    bt = read(b)
    if reschool:
        bt = sub1(r'SpellTomeIllusionLowPoly\.nif(?=\r?$)', 'SpellTomeConjurationLowPoly.nif', bt, tome)
    if tome_fix:
        bt = sub1(rf"^(  Value: '?Spell Tome: ){re.escape(tome_fix[0])}(?='?\r?$)", r'\g<1>' + tome_fix[1], bt, tome)
    if reschool or tome_fix:
        write('Books', b, bt)
    add[LIST_OF_TIER[tier]].append(f'{tome}:{KSP}')
    print(f'{sp} {want or now}: {tier}, cost {COST[sp]} -> list {LIST_OF_TIER[tier]}' + ('  (Psionics -> Entropy)' if reschool else ''))


def append(path_in, out_folder, tomes, level, levels={}):
    t = read(path_in)
    refs = [re.search(r'Reference: (.+?)\r?$', m.group(0), re.M).group(1) for m in ENTRY.finditer(t)]
    assert not set(tomes) & set(refs), f'{os.path.basename(path_in)} already has these tomes: rerun 04 and 16 first'
    nl = '\r\n' if '\r\n' in t else '\n'
    last = list(ENTRY.finditer(t))[-1]
    t = t[:last.end()] + ''.join(f'- Data:{nl}    Level: {levels.get(fk, level)}{nl}    Reference: {fk}{nl}    Count: 1{nl}'
                                 for fk in tomes) + t[last.end():]
    assert len(ENTRY.findall(t)) == len(refs) + len(tomes)
    write(out_folder, path_in, t)
    print(f'{os.path.basename(path_in).split(" - ")[0]}: {len(refs)} + {len(tomes)}')


for k, tomes in add.items():
    if not tomes:
        continue
    fk, level = FORBIDDEN[k]
    hexid, plugin = fk.split(':', 1)
    append(one := glob.glob(os.path.join(REF, 'KataEGOPatch', 'LeveledItems', f'* - {hexid}_{plugin}.yaml'))[0],
           'LeveledItems', tomes, level)
    loot = glob.glob(os.path.join(ESP, 'LeveledItems', f'* - {LOOT[k]}_Skyrim.esm.yaml'))
    assert len(loot) == 1, (k, loot)
    append(loot[0], 'LeveledItems', tomes, 1, LOOT_LEVEL)
