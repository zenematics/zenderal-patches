#!/usr/bin/env python3
"""Every spell sold only by chance gets a merchant who always stocks it (curator, 2026-12-05).

After Master Tomes Patch tools/01 and tools/19-22 gave each school's Master tomes one merchant, 73 spells could still only be bought by chance: low
ranks of lines that never reach Master (left off the school merchants on purpose), Entropy lines below Master, the
Mysticals and the Triumvirate bundles' Expert/Master tomes. The curator's placement: Novice/Apprentice in Riverville,
Adept/Expert in Ark, and Psionics with the Shrouded Mage of the Drunken Bee ("Psionics is illegal"). Their old random
sources (the shared trader lists) are left as they are: these merchants always have them, others may.

New lists (UseAll + CalculateFromAllLevelsLessThanOrEqualPlayer; Level 1, Mysticals 20 as on Torius' list):
  ZP_Tarhutie_Tomes 000814      on her hook Tarhutie_CustomMerchandise 0302F7 (Riverville; Light Magic, Elementalism)
  ZP_Kurro_Tomes 000815         on his hook Kurro_CustomMerchandise 0302F4 (Riverville general store; Mentalism utility)
  ZP_DrunkenBeeMage_Tomes 000816 in the Drunken Bee Shrouded Mage's chest 1C1E79 (Riverville; Psionics, Entropy)
  ZP_Ora_Tomes 000817           on her hook OraSteinschlag_CustomMerchandise 0302E3 (Ark marketplace; Light Magic)
  ZP_UndercityMage_Tomes 000818 on the Undercity Shrouded Mage's hook 0302F0 (Ark; Entropy, the forbidden Mysticals),
                                which tools/24 writes: it appends this list there
  ZP_Gabor_Tomes 000819         on his hook GaborGaboff_CustomMerchandise 0302D4 (Ark; the Light Magic Mysticals)
Overrides (this plugin owns them): 0302F4 and 0302E3 = Apocalypse's records (the winners) + the list; 0302D4 = Forgotten
Stories' empty record + the list; chest 1C1E79 = Apocalypse's record + the list.

Triumvirate bundles: Tarhutie's (Warlock Destruction), Aurora's (Warlock Conjuration/Illusion, 0302F1) and Sister Envy's
(Shadow Mage, 0302ED) hooks are flattened the way tools/19 flattens Torius': their Expert/Master bundles have
ChanceNone 100%, so each bundle on the hook is replaced by its tomes (Prophecy's copy of a bundle where it takes
granted tomes out), Level 1, Master bundles 15. tools/24 then strips other merchants' exclusive tomes from them, so run
this before 24.

Each tome below came from the website importer's trace (2026-12-05); each non-Mystical row's spell name is asserted.
"""
import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
REF = os.path.join(ROOT, 'reference')
ESP = os.path.join(ROOT, 'src', 'MagicPatches', 'MagicPatchesESP')
LI = os.path.join(ESP, 'LeveledItems')
ME, FS, APO = 'Zenderal - Magic Patches.esp', 'Enderal - Forgotten Stories.esm', 'Apocalypse - Magic of Skyrim.esp'
TVR = 'Triumvirate - Mage Archetypes.esp'
LEVEL = {'Novice': 1, 'Apprentice': 1, 'Adept': 1, 'Expert': 1, 'Mystical': 20}
NL = '\n'

# merchant: (list FormKey hex, EditorID, tomes (FormKey, spell, tier))
MERCHANTS = {
    'Tarhutie': ('000814', 'ZP_Tarhutie_Tomes', [
    ('04DC92:Skyrim.esm', 'Circle of Protection (Rank I)', 'Novice'),
    ('135730:Skyrim.esm', 'Circle of Protection (Rank II)', 'Apprentice'),
    ('112679:Skyrim.esm', 'Life Absorption (Rank I)', 'Novice'),
    ('12E176:Skyrim.esm', 'Life Absorption (Rank II)', 'Apprentice'),
    ('135728:Skyrim.esm', 'Turn Undead (Rank I)', 'Novice'),
    ('135727:Skyrim.esm', 'Turn Undead (Rank II)', 'Apprentice'),
    ('001CE3:Enderal SE - Gameplay Overhaul.esp', 'Holy Sun Beam (Rank I)', 'Apprentice'),
    ('0008AC:Enderal SE - Gameplay Overhaul.esp', 'Resistance against Poison (Rank I)', 'Apprentice'),
    ('044F13:Skyrim.esm', 'Flame Bite (Rank I)', 'Novice'),
    ('12E139:Skyrim.esm', 'Flame Bite (Rank II)', 'Apprentice'),
    ('051529:Skyrim.esm', 'Grounding (Rank I)', 'Novice'),
    ('12E131:Skyrim.esm', 'Grounding (Rank II)', 'Apprentice'),
    ('02A426:Skyrim.esm', 'Ice Breath (Rank I)', 'Novice'),
    ('12E135:Skyrim.esm', 'Ice Breath (Rank II)', 'Apprentice'),
    ]),
    'Kurro': ('000815', 'ZP_Kurro_Tomes', [
    ('000863:Enderal SE - Gameplay Overhaul.esp', 'Magelight (Rank I)', 'Novice'),
    ('000864:Enderal SE - Gameplay Overhaul.esp', 'Magelight (Rank II)', 'Novice'),
    ('00086C:Enderal SE - Gameplay Overhaul.esp', 'Magelight (Rank III)', 'Apprentice'),
    ('04DC93:Skyrim.esm', 'Candlelight (Rank I)', 'Novice'),
    ('129137:Skyrim.esm', 'Candlelight (Rank II)', 'Novice'),
    ('044E5F:Skyrim.esm', 'Candlelight (Rank III)', 'Apprentice'),
    ('048323:Skyrim.esm', 'Detect Dead', 'Apprentice'),
    ('04D007:Skyrim.esm', 'Detect Life', 'Apprentice'),
    ('01FEBA:Enderal - Forgotten Stories.esm', 'Essence Gift (Rank I)', 'Novice'),
    ('01FEBB:Enderal - Forgotten Stories.esm', 'Essence Gift (Rank II)', 'Apprentice'),
    ('01EFD3:Enderal - Forgotten Stories.esm', 'Spectral Chest (Rank I)', 'Apprentice'),
    ('0F7695:Skyrim.esm', 'Water Breathing (Rank I)', 'Apprentice'),
    ]),
    'Drunken Bee mage': ('000816', 'ZP_DrunkenBeeMage_Tomes', [
    ('137794:Skyrim.esm', 'Silence (Rank I)', 'Apprentice'),
    ('000877:Enderal SE - Gameplay Overhaul.esp', 'Night Eye', 'Apprentice'),
    ('118052:Skyrim.esm', 'Clairvoyance', 'Novice'),
    ('00B34D:KataPUMB_SpellPackage.esp', 'Mantra of Concealment', 'Apprentice'),
    ('00B34B:KataPUMB_SpellPackage.esp', 'Mantra of Distraction', 'Novice'),
    ('0083FE:Enderal SE - Gameplay Overhaul.esp', 'Banish (Rank I)', 'Apprentice'),
    ('11C38C:Skyrim.esm', 'Death Breath (Rank I)', 'Novice'),
    ('11C392:Skyrim.esm', 'Death Breath (Rank II)', 'Apprentice'),
    ('0672AA:Skyrim.esm', 'Soul Trap (Rank I)', 'Apprentice'),
    ('137449:Skyrim.esm', 'Summon Ancestor', 'Apprentice'),
    ('0E426B:Skyrim.esm', 'Summon Ghostly Wolf', 'Apprentice'),
    ]),
    'Ora': ('000817', 'ZP_Ora_Tomes', [
    ('0008A6:Enderal SE - Gameplay Overhaul.esp', 'Healing Aura (Rank I)', 'Adept'),
    ('0008A7:Enderal SE - Gameplay Overhaul.esp', 'Healing Aura (Rank II)', 'Expert'),
    ('001D0C:Enderal SE - Gameplay Overhaul.esp', 'Holy Sun Beam (Rank II)', 'Adept'),
    ('001E45:Enderal SE - Gameplay Overhaul.esp', 'Holy Sun Beam (Rank III)', 'Expert'),
    ('0008AD:Enderal SE - Gameplay Overhaul.esp', 'Resistance against Poison (Rank II)', 'Adept'),
    ('00ACAC:KataPUMBSpellPack.esp', 'Holy Veil', 'Expert'),
    ]),
    'Undercity mage': ('000818', 'ZP_UndercityMage_Tomes', [
    ('0083FF:Enderal SE - Gameplay Overhaul.esp', 'Banish (Rank II)', 'Adept'),
    ('008400:Enderal SE - Gameplay Overhaul.esp', 'Banish (Rank III)', 'Expert'),
    ('1379DE:Skyrim.esm', 'Death Breath (Rank III)', 'Adept'),
    ('1377A9:Skyrim.esm', 'Soul Trap (Rang II)', 'Adept'),
    ('13744B:Skyrim.esm', 'Summon Fire Elemental (Rank I)', 'Adept'),
    ('13793D:Skyrim.esm', 'Summon Fire Elemental (Rank II)', 'Expert'),
    ('13744A:Skyrim.esm', 'Summon Frost Elemental (Rank I)', 'Adept'),
    ('13793C:Skyrim.esm', 'Summon Frost Elemental (Rank II)', 'Expert'),
    ('11C387:Skyrim.esm', 'Summon Mud Elemental (Rank I)', 'Adept'),
    ('13793B:Skyrim.esm', 'Summon Mud Elemental (Rank II)', 'Expert'),
    ('1376C7:Skyrim.esm', 'Summon Soil Elemental (Rank I)', 'Adept'),
    ('13793E:Skyrim.esm', 'Summon Soil Elemental (Rank II)', 'Expert'),
    ('13793A:Skyrim.esm', 'Summon Elemental Wolf', 'Expert'),
    ('0E426C:Skyrim.esm', 'Summon Ghostly Black Bear', 'Adept'),
    ('00081B:EGO - KataPUMB Spell Package.esp', 'Summon Ghostly War Horse', 'Expert'),
    ('001DFD:Enderal SE - Gameplay Overhaul.esp', 'Deathstorm (Mystical)', 'Mystical'),
    ('01EC4F:Enderal - Forgotten Stories.esm', 'Summon Abomination (Mystical)', 'Mystical'),
    ('001DFB:Enderal SE - Gameplay Overhaul.esp', 'Hysteria (Mystical)', 'Mystical'),
    ('001DFC:Enderal SE - Gameplay Overhaul.esp', 'Mindstorm (Mystical)', 'Mystical'),
    ('01EC51:Enderal - Forgotten Stories.esm', 'Purge (Mystical)', 'Mystical'),
    ]),
    'Gabor': ('000819', 'ZP_Gabor_Tomes', [
    ('001F84:Enderal SE - Gameplay Overhaul.esp', 'Lightblade (Mystical)', 'Mystical'),
    ('01EFE2:Enderal - Forgotten Stories.esm', 'Panacea (Mystical)', 'Mystical'),
    ]),
}
# hooks to override with the list appended: merchant -> (reference tree, hook hex, its plugin, entries expected)
HOOKS = {'Kurro': (('mods', 'Apocalypse'), '0302F4', FS, 12), 'Ora': (('mods', 'Apocalypse'), '0302E3', FS, 13),
         'Gabor': (('base', 'EnderalFS'), '0302D4', FS, 0)}
CHEST = ('Drunken Bee mage', ('mods', 'Apocalypse'), '1C1E79', APO)
# Triumvirate hooks flattened: merchant -> (hook hex, entries expected)
FLAT = {'Tarhutie': ('0302F7', 7), 'Aurora': ('0302F1', 10), 'Sister Envy': ('0302ED', 13)}


def read(p):
    return open(p, encoding='utf-8', newline='').read()


def save(path, t):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(t)


def one(pattern):
    hits = glob.glob(pattern)
    assert len(hits) == 1, (pattern, hits)
    return hits[0]


def entry(fk, level):
    return f'- Data:{NL}    Level: {level}{NL}    Reference: {fk}{NL}    Count: 1{NL}'


# Every tome exists, once, and (Mysticals teach by script) teaches the spell named.
books, spells = {}, {}
for kind, out in (('Books', books), ('Spells', spells)):
    for p in glob.glob(os.path.join(REF, 'base', '*', kind, '*.yaml')) + glob.glob(os.path.join(REF, 'mods', '*', kind, '*.yaml')) \
            + glob.glob(os.path.join(REF, 'mods', 'EGO', 'esp', kind, '*.yaml')):
        m = re.search(r'^FormKey: (.+?)\r?$', read(p), re.M)
        if m:
            out.setdefault(m.group(1), []).append(p)
every = [x for _, _, tomes in MERCHANTS.values() for x in tomes]
assert len(every) == len({fk for fk, *_ in every}) == 65, len(every)
NAME = re.compile(r"^Name:\r?\n(?:  .*\r?\n)*?\s+(?:Value|String): '?(.+?)'?\r?$", re.M)
for fk, name, tier in every:
    assert fk in books, fk
    if tier == 'Mystical':
        continue
    sp = {m.group(1) for b in books[fk] for m in [re.search(r'^\s+Spell: (.+?)\r?$', read(b), re.M)] if m}
    assert len(sp) == 1, (fk, sp)
    # the name as some copy of the spell has it (EGO and others rename/re-rank Enderal's lines)
    got = {m.group(1) for s in spells[sp.pop()] for m in [NAME.search(read(s))] if m}
    assert name in got, (fk, got, name)

lists = {}
for who, (hexid, edid, tomes) in MERCHANTS.items():
    fk = f'{hexid}:{ME}'
    lists[who] = fk
    save(os.path.join(LI, f'{edid} - {hexid}_{ME}.yaml'),
         f'FormKey: {fk}{NL}EditorID: {edid}{NL}Flags:{NL}- CalculateFromAllLevelsLessThanOrEqualPlayer{NL}- UseAll{NL}'
         f'Entries:{NL}' + ''.join(entry(t, LEVEL[tier]) for t, _, tier in tomes))
    print(f'{edid}: {len(tomes)} tomes')

for who, (tree, hexid, plugin, want) in HOOKS.items():
    src = one(os.path.join(REF, *tree, 'LeveledItems', f'* - {hexid}_{plugin}.yaml'))
    t = read(src).replace('\r\n', NL)
    assert len(re.findall(r'Reference: ', t)) == want, (hexid, want)
    if 'Entries:' not in t:
        t = t.rstrip(NL) + f'{NL}Entries:{NL}'
    save(os.path.join(LI, os.path.basename(src)), t.rstrip(NL) + NL + entry(lists[who], 1))
    print(f'{os.path.basename(src)[:-5]}: {want} entries + {lists[who]}')

who, tree, hexid, plugin = CHEST
src = one(os.path.join(REF, *tree, 'Containers', f'* - {hexid}_{plugin}.yaml'))
t = read(src)
nl = '\r\n' if '\r\n' in t else NL
ITEM = re.compile(r'^- Item:\r?\n    Item: (.+?)\r?\n(?:    Count: .*\r?\n)?', re.M)
before = [m.group(1) for m in ITEM.finditer(t)]
assert lists[who] not in before and len(before) == 32, len(before)
last = list(ITEM.finditer(t))[-1]
t = t[:last.end()] + f'- Item:{nl}    Item: {lists[who]}{nl}    Count: 1{nl}' + t[last.end():]
assert len(list(ITEM.finditer(t))) == len(before) + 1
os.makedirs(os.path.join(ESP, 'Containers'), exist_ok=True)
save(os.path.join(ESP, 'Containers', os.path.basename(src)), t)
print(f'{os.path.basename(src)[:-5]}: {len(before)} items + {lists[who]}')

# Triumvirate's hooks: each bundle replaced by its tomes (tools/19's flatten).
TVR_TREES = [os.path.join(ROOT, 'src', 'Prophecy', 'ProphecyESP', 'LeveledItems'),
             os.path.join(REF, 'mods', 'TriumvirateEnderalPatch', 'LeveledItems')]


def flatten(ref, level, flat, seen):
    hexid, plugin = ref.split(':', 1)
    assert plugin == TVR, ref
    src = next((h for d in TVR_TREES for h in glob.glob(os.path.join(d, f'* - {hexid}_{plugin}.yaml'))), None)
    if src is None:                                  # an item: a tome, or a staff the hook sells as it is
        assert glob.glob(os.path.join(REF, 'mods', 'Triumvirate', '*', f'* - {hexid}_{plugin}.yaml')), ref
        if ref not in seen:
            seen.add(ref)
            flat.append((ref, level))
        return
    if '_100_' in os.path.basename(src):
        level = 15
    for sub in re.findall(r'Reference: (.+?)\r?$', read(src), re.M):
        flatten(sub, level, flat, seen)


for who, (hexid, want) in FLAT.items():
    src = one(os.path.join(REF, 'mods', 'TriumvirateEnderalPatch', 'LeveledItems', f'* - {hexid}_{FS}.yaml'))
    t = read(src).replace('\r\n', NL)
    refs = re.findall(r'Reference: (.+)', t)
    assert len(refs) == want, (hexid, len(refs), want)
    flat, seen = [], set()
    for ref in refs:
        flatten(ref, 1, flat, seen)
    extra = [(lists[who], 1)] if who in lists else []
    save(os.path.join(LI, os.path.basename(src)),
         t[:t.index('Entries:')] + f'Entries:{NL}' + ''.join(entry(r, lv) for r, lv in flat + extra))
    print(f'{os.path.basename(src)[:-5]}: {want} bundles/items flattened to {len(flat)}' + (f' + {extra[0][0]}' if extra else ''))
