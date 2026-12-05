#!/usr/bin/env python3
"""Overlapping spells from different packs become ranks of one spell (curator, 2026-12-05).

Where Enderal, Kata and Apocalypse each ship a spell doing the same thing, they keep their own mechanics but share one
name, "<Line> (Rank N)", ordered by Mana cost and strength; costs, tiers and tome prices are set so the ranks climb.
One entry per line in LINES; each rank lists the records to change. Every edit is asserted.

  Telekinesis
    Rank I    Telekinesis (Enderal)            pulls objects; concentration, 10/s, Adept. Unchanged but the name.
    Rank II   Force Grab (Kata Magic Package)  pulls objects and creatures; concentration. 100/s -> 20/s, Master ->
                                               Expert. Tome 860 -> 220 gold. Still handed out by Kata's injection
                                               (tier C lists, level 36).
    Rank III  Telekinetic Gauntlet (Apocalypse) holds a creature 10 s, -50% magic resistance; 102, Master. Its two
                                               effects are named Telekinesis. Tome now also sold beside the other
                                               Master tomes (trader list D, level 15), not only Master loot.
  Grave Curse
    Rank I-III Grave Curse (Enderal)          curse a living target; if it dies cursed it explodes for 50% of its base
                                               Health. Adept 48 / Expert 66 / Master 85. Unchanged.
    Rank IV   Corpse Explosion (Apocalypse)    explode any corpse now for 40% of its max Health. Adept -> Master,
                                               76 -> 110. Tome 170 -> 420 (Grave Curse III's is 290; Apocalypse's Master
                                               tomes 355-425). Still sold by the Shrouded Mage. Its proc spell keeps
                                               its name (no tome, never shown in the spell list).
  Create Illusion
    Rank I    Create Illusion (EGO)            a decoy that distracts enemies for 30 s. Apprentice -> Novice, 53 -> 25.
                                               Tome 50 -> 40.
    Rank II   Pale Shadow (Apocalypse)         the target enemy is attacked by its own 1-Health image. Novice ->
                                               Apprentice, 21 -> 45. Tome 55 -> 110.
    Rank III  Evil Twin (Apocalypse)           while concentrating, images of every nearby enemy attack them.
                                               Adept, 27/s (unchanged).
    Rank IV   Spectral Warband (Apocalypse)    images of every ally in combat within 75 ft fight for 60 s (the
                                               Phasmalists' theme: allies). Master -> Expert, 216 -> 120. Tome
                                               420 -> 300. Loot only (unchanged).
    Rank V    Mirror Entity (Apocalypse)       you control an image of a humanoid; you can still cast. Master, 148
                                               (unchanged); loot only (unchanged).
                                               Each Apocalypse rank's main effect is renamed Create Illusion; the
                                               "- FX" effects, Pale Shadow's scroll and staff and Mirror Entity's
                                               scroll keep their names.

Sources: a record this plugin already overrides (an Apocalypse spell from 02) is edited in place; anything else is
copied from the reference tree named in the table, which must hold the load-order winner (checked 2026-12-05).
Runs after 16 (it adds to 16's trader list D): 02 -> 03 -> 11 -> 14, 04, 08, 16, then 17.
"""
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
REF = os.path.join(ROOT, 'reference')
ESP = os.path.join(ROOT, 'src', 'MagicPatches', 'MagicPatchesESP')
URC = os.path.join(ROOT, 'src', 'UnresolvedRefsCleanup', 'UnresolvedRefsCleanupESP')
APO = 'Apocalypse - Magic of Skyrim.esp'
KMP = 'KataPUMB_SpellPackage.esp'
EGO = 'Enderal SE - Gameplay Overhaul.esp'
TREES = {'Skyrim.esm': ('base', 'Skyrim'), APO: ('mods', 'Apocalypse'), KMP: ('mods', 'KataPUMB_SpellPackage'),
         EGO: ('mods', 'EGO', 'esp')}

HALF_COST = {'Alteration': {'Novice': '0F2CA6', 'Apprentice': '0C44B7', 'Adept': '0C44B8', 'Expert': '0C44B9',
                            'Master': '0C44BA'},
             'Conjuration': {'Novice': '0F2CA7', 'Apprentice': '0C44BB', 'Adept': '0C44BC', 'Expert': '0C44BD',
                             'Master': '0C44BE'},    # Conjuration = Entropy
             'Illusion': {'Novice': '0F2CA9', 'Apprentice': '0C44C3', 'Adept': '0C44C4', 'Expert': '0C44C5',
                          'Master': '0C44C6'}}     # Illusion = Psionics

# folder, FormKey, {'name': (old, new)} plus optional 'cost', 'tier' (school, level), 'value', 'text': [(old, new)]
LINES = {
    'Telekinesis': [
        [('Spells', f'01A4CC:Skyrim.esm', {'name': ('Telekinesis', 'Telekinesis (Rank I)')}),
         ('Books', f'1377A2:Skyrim.esm', {'name': ('Spell Tome: Telekinesis', 'Spell Tome: Telekinesis (Rank I)')})],
        [('Spells', f'00C097:{KMP}', {'name': ('Force Grab', 'Telekinesis (Rank II)'), 'cost': 20,
                                      'tier': ('Alteration', 'Expert')}),
         ('Books', f'00C098:{KMP}', {'name': ('Spell Tome: Force Grab', 'Spell Tome: Telekinesis (Rank II)'),
                                     'value': 220})],
        [('Spells', f'002E2A:{APO}', {'name': ('Telekinetic Gauntlet', 'Telekinesis (Rank III)')}),
         ('Books', f'03C52C:{APO}', {'name': ('Spell Tome: Telekinetic Gauntlet', 'Spell Tome: Telekinesis (Rank III)'),
                                     'text': [('Telekinetic Gauntlet', 'Telekinesis (Rank III)')]}),
         ('MagicEffects', f'099006:{APO}', {'name': ('Telekinetic Gauntlet', 'Telekinesis')}),
         ('MagicEffects', f'099008:{APO}', {'name': ('Telekinetic Gauntlet', 'Telekinesis')})],
    ],
    'Create Illusion': [
        [('Spells', f'001CCE:{EGO}', {'name': ('Create Illusion', 'Create Illusion (Rank I)'), 'cost': 25,
                                      'tier': ('Illusion', 'Novice')}),
         ('Books', f'001CE5:{EGO}', {'name': ('Spell Tome: Create Illusion', 'Spell Tome: Create Illusion (Rank I)'),
                                     'value': 40})],
        [('Spells', f'08558A:{APO}', {'name': ('Pale Shadow', 'Create Illusion (Rank II)'), 'cost': 45,
                                      'tier': ('Illusion', 'Apprentice')}),
         ('Books', f'08970C:{APO}', {'name': ('Spell Tome: Pale Shadow', 'Spell Tome: Create Illusion (Rank II)'),
                                     'value': 110, 'text': [('Pale Shadow', 'Create Illusion (Rank II)')]}),
         ('MagicEffects', f'085582:{APO}', {'name': ('Pale Shadow', 'Create Illusion')})],
        [('Spells', f'037332:{APO}', {'name': ('Evil Twin', 'Create Illusion (Rank III)')}),
         ('Books', f'03E605:{APO}', {'name': ('Spell Tome: Evil Twin', 'Spell Tome: Create Illusion (Rank III)'),
                                     'text': [('Evil Twin', 'Create Illusion (Rank III)')]}),
         ('MagicEffects', f'020FD4:{APO}', {'name': ('Evil Twin', 'Create Illusion')})],
        [('Spells', f'085579:{APO}', {'name': ('Spectral Warband', 'Create Illusion (Rank IV)'), 'cost': 120,
                                      'tier': ('Illusion', 'Expert')}),
         ('Books', f'08970E:{APO}', {'name': ('Spell Tome: Spectral Warband', 'Spell Tome: Create Illusion (Rank IV)'),
                                     'value': 300, 'text': [('Spectral Warband', 'Create Illusion (Rank IV)')]}),
         ('MagicEffects', f'085576:{APO}', {'name': ('Spectral Warband', 'Create Illusion')})],
        [('Spells', f'037E1A:{APO}', {'name': ('Mirror Entity', 'Create Illusion (Rank V)')}),
         ('Books', f'03E612:{APO}', {'name': ('Spell Tome: Mirror Entity', 'Spell Tome: Create Illusion (Rank V)'),
                                     'text': [('Mirror Entity', 'Create Illusion (Rank V)')]}),
         ('MagicEffects', f'037E19:{APO}', {'name': ('Mirror Entity', 'Create Illusion')})],
    ],
    'Grave Curse': [            # Ranks I-III are Enderal's own (_25E/_35E/_50E_FS_CorpseExplosion), already named so
        [('Spells', f'1212EB:{APO}', {'name': ('Corpse Explosion', 'Grave Curse (Rank IV)'), 'cost': 110,
                                      'tier': ('Conjuration', 'Master')}),
         ('Books', f'03D04D:{APO}', {'name': ('Spell Tome: Corpse Explosion', 'Spell Tome: Grave Curse (Rank IV)'),
                                     'value': 420, 'text': [('Corpse Explosion', 'Grave Curse (Rank IV)')]}),
         ('MagicEffects', f'1212EA:{APO}', {'name': ('Corpse Explosion', 'Grave Curse')})],
    ],
}
# tomes added to a list this plugin already owns: (list file glob, level, tome)
ADD_TO_LISTS = [('* - 14479B_Skyrim.esm.yaml', 15, f'03C52C:{APO}')]      # _00ETraderSpellBooksLevelD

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


def source(folder, fk):
    """Apocalypse's spells come from 02's cost-ladder overrides; every other record from its winning reference copy,
    so a rerun starts from the original names."""
    hexid, plugin = fk.split(':', 1)
    if folder == 'Spells' and plugin == APO:
        return one(os.path.join(ESP, folder, f'* - {hexid}_{plugin}.yaml'))
    # Unresolved References Cleanup loads last and overrides some of these minus dangling refs: start from its copy
    # so ours stays clean (it then wins until its own regeneration picks ours up).
    cleaned = glob.glob(os.path.join(URC, folder, f'* - {hexid}_{plugin}.yaml'))
    if cleaned:
        return cleaned[0]
    return one(os.path.join(REF, *TREES[plugin], folder, f'* - {hexid}_{plugin}.yaml'))


def sub1(pattern, repl, text, what):
    text, n = re.subn(pattern, repl, text, flags=re.M)
    assert n == 1, (what, pattern, n)
    return text


def set_name(t, old, new, what):
    """Plain (`Value:`) or localized (`Values:` list, English entry) name."""
    q = lambda s: f"(?:{re.escape(s)}|'{re.escape(s)}')"
    pat = rf"^(Name:\r?\n  TargetLanguage: English\r?\n(?:  Value: |  Values:\r?\n  - Language: English\r?\n    String: )){q(old)}(?=\r?$)"
    if not re.search(pat, t, re.M):
        assert re.search(rf'^(  Value: |    String: )\'?{re.escape(new)}', t, re.M) is None, \
            f'{what} already renamed: rerun the step that writes it (02 for Apocalypse spells)'
    new_q = f"'{new}'" if ':' in new else new
    return sub1(pat, r'\g<1>' + new_q.replace('\\', r'\\'), t, what)


def english_only(t):
    """Base Enderal is localized; this plugin is not, so its build keeps the English string only (and writes an empty
    string where the source had none). Write the YAML the way it builds, so it round-trips."""
    t = re.sub(r"^(  TargetLanguage: English\r?\n)  Values:\r?\n  - Language: English\r?\n    String: (.*?)(\r?\n)"
               r"(?:  - Language: .*\r?\n    String: .*\r?\n)*", r'\g<1>  Value: \g<2>\g<3>', t, flags=re.M)
    return re.sub(r"^(  TargetLanguage: English(\r?\n))(?!  Value)", r"\g<1>  Value: ''\g<2>", t, flags=re.M)


for line, ranks in LINES.items():
    for rank in ranks:
        for folder, fk, ch in rank:
            p = source(folder, fk)
            t = read(p)
            t = set_name(t, *ch['name'], fk)
            if 'cost' in ch:
                t = sub1(r'^BaseCost: \d+(?=\r?$)', f"BaseCost: {ch['cost']}", t, fk)
            if 'tier' in ch:
                school, level = ch['tier']
                t = sub1(r'^HalfCostPerk: .+?(?=\r?$)', f'HalfCostPerk: {HALF_COST[school][level]}:Skyrim.esm', t, fk)
            if 'value' in ch:
                t = sub1(r'^Value: \d+(?=\r?$)', f"Value: {ch['value']}", t, fk)
            for old, new in ch.get('text', []):
                assert t.count(old) == 1, (fk, old)
                t = t.replace(old, new)
            t = english_only(t)
            write(os.path.join(ESP, folder, os.path.basename(p)), t)
            print(f'{line}: {folder}/{fk.split(":")[0]} -> {ch["name"][1]}'
                  + ''.join(f', {k} {ch[k]}' for k in ('cost', 'tier', 'value') if k in ch))

for pattern, level, tome in ADD_TO_LISTS:
    p = one(os.path.join(ESP, 'LeveledItems', pattern))
    t = read(p)
    refs = [re.search(r'Reference: (.+?)\r?$', m.group(0), re.M).group(1) for m in ENTRY.finditer(t)]
    assert tome not in refs, f'{tome} already in {os.path.basename(p)}: rerun 16 first'
    nl = '\r\n' if '\r\n' in t else '\n'
    last = list(ENTRY.finditer(t))[-1]
    t = t[:last.end()] + f'- Data:{nl}    Level: {level}{nl}    Reference: {tome}{nl}    Count: 1{nl}' + t[last.end():]
    assert len(ENTRY.findall(t)) == len(refs) + 1
    write(p, t)
    print(f'{os.path.basename(p).split(" - ")[0]}: + {tome} at level {level} -> {len(refs) + 1}')
