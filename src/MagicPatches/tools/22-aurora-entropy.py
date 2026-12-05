#!/usr/bin/env python3
"""Aurora Leklerk (her camp, NQ07) sells Entropy, the other masters' shape (curator, 2026-12-05).

Every Master Entropy spell players can get and the lower ranks of those lines (Novice/Apprentice only there: Summon
Lost One I-II, the Summon Mystic weapons I-II, Death Spark I-II...; Summon Spirit's EGO ranks Ghostly Horse, Spider and
Vatyr included). Master Entropy is hers alone (tools/24); no quest lock, the Master tier opens at Level 15. Her
Triumvirate Warlock bundles on her hook AuroraLeklerk_CustomMerchandise 0302F1 stay (tools/23 flattens them; she is the only
merchant for four Warlock Psionics spells; Decrepify already went to Sister Envy). Adept/Expert Entropy spells outside
the Master lines are not added: the Shrouded Mages and Sister Envy's old lists keep them.

Not in her list, on purpose (curator's enemy/quest-only rule, tools/24 keeps them off every list):
  Call the Glacier Hound, Summon Sun Fylgja - Triumvirate's Master tomes in the Myths and Legends reward chest
    _00E_NQ29_BossChest 14BECE, which Prophecy owns (and loads after this plugin): they stay that quest's reward.
  Summon Gargoyle Guardian - carried by Gargoyles in Enderal's boss (aaaDLC1EncGargoyleBoss1).

  ZP_Aurora_EntropyTomes 000803 (new, UseAll + CalculateFromAllLevelsLessThanOrEqualPlayer): TOMES below.
    Novice-Expert at Level 1, Master 15.
  _00E_Merchant_FS_NQ07_Aurora 024A7C (override, this plugin owns it): EGO's record (the winner) + 000803.
Kata Fixes' script stops injecting Death Beam VI and Ritual of the Damned (Kata Magic Package). TOMES came from the
website importer's trace (2026-12-05); each row's spell name, school (Conjuration half-cost perk = Entropy) and tier
are asserted.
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
AURORA_LIST = f'000803:{ME}'
LEVEL = {'Novice': 1, 'Apprentice': 1, 'Adept': 1, 'Expert': 1, 'Master': 15}
ENT_PERKS = {'0F2CA7': 'Novice', '0C44BB': 'Apprentice', '0C44BC': 'Adept', '0C44BD': 'Expert', '0C44BE': 'Master'}
CHEST_DROP = set()

# tome FormKey, spell name, tier
TOMES = [
    ('00614D:KataPUMBSpellPack.esp', 'Curse of Fragility (Rank I)', 'Novice'),
    ('11C38E:Skyrim.esm', 'Death Spark (Rank I)', 'Novice'),
    ('1377AF:Skyrim.esm', 'Revive (Rank I)', 'Novice'),
    ('00616A:KataPUMBSpellPack.esp', 'Summon Lost One (Rank I): Warrior', 'Novice'),
    ('00616B:KataPUMBSpellPack.esp', 'Summon Lost One (Rank II): Archer', 'Novice'),
    ('137987:Skyrim.esm', 'Summon Mystic Battleaxe (Rank I)', 'Novice'),
    ('137982:Skyrim.esm', 'Summon Mystic Bow (Rank I)', 'Novice'),
    ('043259:Skyrim.esm', 'Summon Mystic Dagger (Rank I)', 'Novice'),
    ('0E426D:Skyrim.esm', 'Summon Mystic Sword (Rank I)', 'Novice'),
    ('00616E:KataPUMBSpellPack.esp', 'Curse of Fragility (Rank II)', 'Apprentice'),
    ('11C390:Skyrim.esm', 'Death Spark (Rank II)', 'Apprentice'),
    ('1377B4:Skyrim.esm', 'Revive (Rank II)', 'Apprentice'),
    ('00616C:KataPUMBSpellPack.esp', 'Summon Ghostly Horse', 'Apprentice'),
    ('00616D:KataPUMBSpellPack.esp', 'Summon Ghostly Spider', 'Apprentice'),
    ('006170:KataPUMBSpellPack.esp', 'Summon Lost One (Rank III): Mage', 'Apprentice'),
    ('137988:Skyrim.esm', 'Summon Mystic Battleaxe (Rank II)', 'Apprentice'),
    ('137983:Skyrim.esm', 'Summon Mystic Bow (Rank II)', 'Apprentice'),
    ('04325A:Skyrim.esm', 'Summon Mystic Dagger (Rank II)', 'Apprentice'),
    ('13797E:Skyrim.esm', 'Summon Mystic Sword (Rank II)', 'Apprentice'),
    ('006171:KataPUMBSpellPack.esp', 'Summon Spirit (Rank III): Pus Beetle', 'Apprentice'),
    ('02F2A3:Enderal - Forgotten Stories.esm', 'Chaos Nova (Rank I)', 'Adept'),
    ('006172:KataPUMBSpellPack.esp', 'Curse of Fragility (Rank III)', 'Adept'),
    ('1379E1:Skyrim.esm', 'Death Spark (Rank III)', 'Adept'),
    ('00617B:KataPUMBSpellPack.esp', 'Entropic Aura (Rank I)', 'Adept'),
    ('02F28A:Enderal - Forgotten Stories.esm', 'Grave Curse (Rank I)', 'Adept'),
    ('1377B3:Skyrim.esm', 'Revive (Rank III)', 'Adept'),
    ('006174:KataPUMBSpellPack.esp', 'Summon Lost One (Rank IV): Knight', 'Adept'),
    ('137989:Skyrim.esm', 'Summon Mystic Battleaxe (Rank III)', 'Adept'),
    ('137984:Skyrim.esm', 'Summon Mystic Bow (Rank III)', 'Adept'),
    ('04325B:Skyrim.esm', 'Summon Mystic Dagger (Rank III)', 'Adept'),
    ('13797F:Skyrim.esm', 'Summon Mystic Sword (Rank III)', 'Adept'),
    ('006175:KataPUMBSpellPack.esp', 'Summon Spirit (Rank IV): Leopard', 'Adept'),
    ('006176:KataPUMBSpellPack.esp', 'Summon Spirit (Rank V): Lion', 'Adept'),
    ('02F2A4:Enderal - Forgotten Stories.esm', 'Chaos Nova (Rank II)', 'Expert'),
    ('006178:KataPUMBSpellPack.esp', 'Curse of Fragility (Rank IV)', 'Expert'),
    ('1379E2:Skyrim.esm', 'Death Spark (Rank IV)', 'Expert'),
    ('1379E3:Skyrim.esm', 'Death Spark (Rank V)', 'Expert'),
    ('00617C:KataPUMBSpellPack.esp', 'Entropic Aura (Rank II)', 'Expert'),
    ('02F288:Enderal - Forgotten Stories.esm', 'Grave Curse (Rank II)', 'Expert'),
    ('1377B2:Skyrim.esm', 'Revive (Rank IV)', 'Expert'),
    ('006181:KataPUMBSpellPack.esp', 'Summon Ghostly Vatyr', 'Expert'),
    ('00617F:KataPUMBSpellPack.esp', 'Summon Lost One (Rank V): Lich', 'Expert'),
    ('13798A:Skyrim.esm', 'Summon Mystic Battleaxe (Rank IV)', 'Expert'),
    ('137985:Skyrim.esm', 'Summon Mystic Bow (Rank IV)', 'Expert'),
    ('04325C:Skyrim.esm', 'Summon Mystic Dagger (Rank IV)', 'Expert'),
    ('137980:Skyrim.esm', 'Summon Mystic Sword (Rank IV)', 'Expert'),
    ('137939:Skyrim.esm', 'Summon Oorbâya (Rank I)', 'Expert'),
    ('006180:KataPUMBSpellPack.esp', 'Summon Spirit (Rank VI): Troll', 'Expert'),
    ('03D5B7:Apocalypse - Magic of Skyrim.esp', 'Banish Living', 'Master'),
    ('02F2A5:Enderal - Forgotten Stories.esm', 'Chaos Nova (Rank III)', 'Master'),
    ('089708:Apocalypse - Magic of Skyrim.esp', 'Conjure Battlemage', 'Master'),
    ('048910:Apocalypse - Magic of Skyrim.esp', 'Conjure Bear Totem', 'Master'),
    ('03D5BB:Apocalypse - Magic of Skyrim.esp', 'Conjure Craftlord', 'Master'),
    ('03D5B8:Apocalypse - Magic of Skyrim.esp', 'Conjure Entropic Assassin', 'Master'),
    ('03D5BA:Apocalypse - Magic of Skyrim.esp', 'Conjure Nether Lich', 'Master'),
    ('006182:KataPUMBSpellPack.esp', 'Curse of Fragility (Rank V)', 'Master'),
    ('003CB9:KataPUMB_SpellPackage.esp', 'Death Beam (Rank VI)', 'Master'),
    ('1379E4:Skyrim.esm', 'Death Spark (Rank VI)', 'Master'),
    ('419B24:Triumvirate - Mage Archetypes.esp', 'Draining Mist', 'Master'),
    ('006184:KataPUMBSpellPack.esp', 'Entropic Aura (Rank III)', 'Master'),
    ('02F289:Enderal - Forgotten Stories.esm', 'Grave Curse (Rank III)', 'Master'),
    ('03D04D:Apocalypse - Magic of Skyrim.esp', 'Grave Curse (Rank IV)', 'Master'),
    ('419B57:Triumvirate - Mage Archetypes.esp', 'Hurl Into Sinistra', 'Master'),
    ('03E611:Apocalypse - Magic of Skyrim.esp', 'Magicka Void', 'Master'),
    ('03D5BC:Apocalypse - Magic of Skyrim.esp', 'Necrowitch', 'Master'),
    ('08970D:Apocalypse - Magic of Skyrim.esp', 'Pull From Eternity', 'Master'),
    ('1377B1:Skyrim.esm', 'Revive (Rank V)', 'Master'),
    ('00717E:KataPUMB_SpellPackage.esp', 'Ritual of the Damned', 'Master'),
    ('006187:KataPUMBSpellPack.esp', 'Summon Lost One (Rank VI): Grotesque', 'Master'),
    ('13798B:Skyrim.esm', 'Summon Mystic Battleaxe (Rank V)', 'Master'),
    ('137986:Skyrim.esm', 'Summon Mystic Bow (Rank V)', 'Master'),
    ('04325D:Skyrim.esm', 'Summon Mystic Dagger (Rank V)', 'Master'),
    ('137981:Skyrim.esm', 'Summon Mystic Sword (Rank V)', 'Master'),
    ('13793F:Skyrim.esm', 'Summon Oorbâya (Rank II)', 'Master'),
    ('006189:KataPUMBSpellPack.esp', 'Summon Spirit (Rank IX): Colossus', 'Master'),
    ('006188:KataPUMBSpellPack.esp', 'Summon Spirit (Rank VIII): Mammoth', 'Master'),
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

assert len({fk for fk, *_ in TOMES}) == len(TOMES) == 76
for fk, name, tier in TOMES:
    s = spells[re.search(r'^\s+Spell: (.+?)\r?$', books[fk], re.M).group(1)]
    got = re.search(r"^Name:\r?\n(?:  .*\r?\n)*?\s+(?:Value|String): '?(.+?)'?\r?$", s, re.M).group(1)
    assert got == name, (fk, got, name)
    perk = re.search(r'^HalfCostPerk: ([0-9A-F]{6}):Skyrim\.esm\r?$', s, re.M).group(1)
    assert ENT_PERKS.get(perk) == tier, (name, perk, tier)

NL = '\n'
lv = (f'FormKey: {AURORA_LIST}{NL}EditorID: ZP_Aurora_EntropyTomes{NL}Flags:{NL}'
      f'- CalculateFromAllLevelsLessThanOrEqualPlayer{NL}- UseAll{NL}Entries:{NL}'
      + ''.join(f'- Data:{NL}    Level: {LEVEL[tier]}{NL}    Reference: {fk}{NL}    Count: 1{NL}' for fk, _, tier in TOMES))
with open(os.path.join(LI, f'ZP_Aurora_EntropyTomes - 000803_{ME}.yaml'), 'w', encoding='utf-8', newline='') as f:
    f.write(lv)

# Her chest: EGO's record (the load-order winner; no tome list in it but her hook) plus her list.
src = glob.glob(os.path.join(REF, 'mods', 'EGO', 'esp', 'Containers', '* - 024A7C_Enderal - Forgotten Stories.esm.yaml'))
assert len(src) == 1, src
t = read(src[0])
nl = '\r\n' if '\r\n' in t else NL
ITEM = re.compile(r'^- Item:\r?\n    Item: (.+?)\r?\n(?:    Count: .*\r?\n)?', re.M)
before = [m.group(1) for m in ITEM.finditer(t)]
gone = [m for m in ITEM.finditer(t) if m.group(1) in CHEST_DROP]
assert not gone and AURORA_LIST not in before
last = list(ITEM.finditer(t))[-1]
add = f'- Item:{nl}    Item: {AURORA_LIST}{nl}    Count: 1{nl}'
t = t[:last.end()] + add + t[last.end():]
for m in reversed(gone):
    t = t[:m.start()] + t[m.end():]
after = [m.group(1) for m in ITEM.finditer(t)]
assert len(after) == len(before) + 1 and '0302F1:Enderal - Forgotten Stories.esm' in after
os.makedirs(os.path.join(ESP, 'Containers'), exist_ok=True)
with open(os.path.join(ESP, 'Containers', os.path.basename(src[0])), 'w', encoding='utf-8', newline='') as f:
    f.write(t)
tiers = collections.Counter(x[2] for x in TOMES)
print(f'ZP_Aurora_EntropyTomes: {len(TOMES)} tomes {dict(tiers)}; chest 024A7C: {len(before)} items + it')
