#!/usr/bin/env python3
"""The Writing on the Wall and The Hollow Man, fitted to the list the way 01 fits Sunfire's Light (2026-12-28).

Shops. Each quest opens its merchant's Master list, so that merchant gets every Master tome of the school:
  Talia Flamedrink (_TWW_Talia_*)  Elementalism, from Torius' list ZP_Torius_ElementalismTomes 000810
  Isra (_THM_Isra_*)               Entropy, from Aurora's list ZP_Aurora_EntropyTomes 000813
Torius' and Aurora's lists are overridden here WITHOUT their Master (Level 15) entries, so without this plugin (a
profile that does not have the quests) they still sell them. The lower list = the mod's own entries, minus
  - tomes EGO retired ("no longer used"),
  - Novice/Apprentice tomes another merchant of ours always stocks (Magic Patches' lists 000814-000819),
  - Fireball III and Chain Lightning III (Magic Patches tools/24: sold nowhere), and Deathstorm's base Enderal tome
    1379E6 (the Undercity mage sells EGO's Mystical one),
plus the lower ranks Torius/Aurora stock and the quest merchant lacks. A Master-list entry that is Expert under EGO
(Soil Elemental II) moves to the lower list.

Rewards. Choices that handed out a retired tome give EGO's top rank of the same line: Fire -> Fireball III, Frost ->
Frostwind III, Lightning -> Chain Lightning III. Each is one tome, once, so the two enemy-only spells stay unsold.
EGO has no Master rank of Life Absorption: that choice of Sunwright's becomes Aegis (Rank IV). "Boon (Rank VI)" is
named (Rank V), as EGO names the tome it gives.

The door. The Hollow Man and Zenderal - Pathless Hand both turned the Undercity market's dead door 0CC545 into their
way in. Pathless Hand keeps it (it is in saves, and Brakk stands outside). Isra gets her own door on the stall's north
side wall, with one of the stall's "Closed!" signs on it, hung on her quest's marker 000D40 like the originals. This
cell override carries Pathless Hand's header and only our two refs: load after Pathless Hand.

Inputs: reference/mods/SunfiresLight, WritingOnTheWall, HollowMan, PathlessHandLive + the books and spells 01 uses.
Run after Magic Patches 24 (it reads Magic Patches' lists). Deletes and writes everything here except 01's two lists.
"""
import glob
import os
import re
import shutil
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
REF = os.path.join(ROOT, 'reference', 'mods')
MP = os.path.join(ROOT, 'src', 'MagicPatches', 'MagicPatchesESP')
ESP = os.path.join(ROOT, 'src', 'MasterTomesPatch', 'MasterTomesPatchESP')
ME = 'Zenderal - Master Tomes Patch.esp'
SFL, TWW, THM = ("Master Tomes - Sunfire's Light.esp", 'Master Tomes - The Writing on the Wall.esp',
                 'Master Tomes - The Hollow Man.esp')
TIERS = {'0F2CA8': 'Novice', '0C44BF': 'Apprentice', '0C44C0': 'Adept', '0C44C1': 'Expert', '0C44C2': 'Master',
         '0F2CA7': 'Novice', '0C44BB': 'Apprentice', '0C44BC': 'Adept', '0C44BD': 'Expert', '0C44BE': 'Master',
         '0F2CAA': 'Novice', '0C44C7': 'Apprentice', '0C44C8': 'Adept', '0C44C9': 'Expert', '0C44CA': 'Master'}
LEVEL = {'Novice': 1, 'Apprentice': 10, 'Adept': 20, 'Expert': 30}
NEVER = {'134821:Skyrim.esm', '13E3CE:Skyrim.esm', '1379E6:Skyrim.esm'}
ENTRY = re.compile(r'^- Data:\n    Level: (\d+)\n    Reference: (.+)\n    Count: 1\n', re.M)


def read(p):
    return open(p, encoding='utf-8', newline='').read().replace('\r\n', '\n')


def save(rel, t):
    p = os.path.join(ESP, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(t)


def one(*parts):
    hits = glob.glob(os.path.join(*parts))
    assert len(hits) == 1, (parts, hits)
    return hits[0]


def index(kind):
    out = {}
    for tree in (('..', 'base', 'Skyrim'), ('..', 'base', 'EnderalFS'), ('EGO', 'esp'), ('KataPUMB',),
                 ('KataPUMB_SpellPackage',), ('KataEGOPatch',), ('Apocalypse',), ('TriumvirateEnderalPatch',)):
        for p in glob.glob(os.path.join(REF, *tree, kind, '*.yaml')):
            t = read(p)
            out[re.search(r'^FormKey: (.+)$', t, re.M).group(1)] = t
    for p in glob.glob(os.path.join(MP, kind, '*.yaml')):
        t = read(p)
        out[re.search(r'^FormKey: (.+)$', t, re.M).group(1)] = t
    return out


books, spells = index('Books'), index('Spells')


def tome(fk):
    """(spell name, tier, retired by EGO?)"""
    b = books[fk]
    s = spells[re.search(r'^\s+Spell: (.+)$', b, re.M).group(1)]
    name = re.search(r"^Name:\n(?:  .*\n)*?\s+(?:Value|String): '?(.+?)'?$", s, re.M).group(1)
    return name, TIERS[re.search(r'^HalfCostPerk: (\w{6}):', s, re.M).group(1)], 'no longer used' in b + s


def entries(t):
    e = [(int(lv), fk) for lv, fk in ENTRY.findall(t)]
    assert len(e) == t.count('Reference: '), 'entry shape changed'
    return e


def build(t, new):
    assert len({fk for _, fk in new}) == len(new) <= 255
    return t.split('Entries:\n')[0] + 'Entries:\n' + ''.join(
        f'- Data:\n    Level: {lv}\n    Reference: {fk}\n    Count: 1\n' for lv, fk in new)


for d in ('Cells', 'DialogTopics'):
    shutil.rmtree(os.path.join(ESP, d), ignore_errors=True)
for p in glob.glob(os.path.join(ESP, 'LeveledItems', '*.yaml')):
    if SFL not in p:
        os.remove(p)

# --- shops ---------------------------------------------------------------------------------------------------------
elsewhere = {fk for h in ('14', '15', '16', '17', '18', '19')
             for _, fk in entries(read(one(MP, 'LeveledItems', f'* - 0008{h}_Zenderal - Magic Patches.esp.yaml')))}
for who, tree, plugin, low_id, master_id, donor_id, masters_want in (
        ('Talia', 'WritingOnTheWall', TWW, '000D64', '000D65', '000810', 22),
        ('Isra', 'HollowMan', THM, '000B04', '000B05', '000813', 28)):
    low_p, master_p = (one(REF, tree, 'LeveledItems', f'* - {i}_{plugin}.yaml') for i in (low_id, master_id))
    donor_p = one(MP, 'LeveledItems', f'* - {donor_id}_Zenderal - Magic Patches.esp.yaml')
    donor = entries(read(donor_p))
    donor_master = [fk for lv, fk in donor if lv == 15]
    assert len(donor_master) == masters_want, (who, len(donor_master))
    low, master, out = [], [], []
    for src, (lv, fk) in [('low', e) for e in entries(read(low_p))] + [('master', e) for e in entries(read(master_p))]:
        name, tier, gone = tome(fk)
        if gone or fk in NEVER or (tier in ('Novice', 'Apprentice') and fk in elsewhere):
            out.append(name)
        elif tier == 'Master':
            master.append((1, fk))
        else:
            low.append((LEVEL[tier] if src == 'master' else lv, fk))
    have = {fk for _, fk in low + master}
    master += [(1, fk) for fk in donor_master if fk not in have]
    added = [(LEVEL[tome(fk)[1]], fk) for lv, fk in donor if lv not in (15, 20) and fk not in have]
    assert set(fk for _, fk in master) == set(donor_master), (who, set(fk for _, fk in master) ^ set(donor_master))
    save(os.path.join('LeveledItems', os.path.basename(low_p)), build(read(low_p), low + added))
    save(os.path.join('LeveledItems', os.path.basename(master_p)), build(read(master_p), master))
    save(os.path.join('LeveledItems', os.path.basename(donor_p)), build(read(donor_p), [e for e in donor if e[0] != 15]))
    print(f'{who}: {len(low + added)} tomes by level ({len(added)} added), {len(master)} Master after the quest; '
          f'out: {", ".join(sorted(out))}')

# --- rewards -------------------------------------------------------------------------------------------------------
AEGIS = '00D23D:KataPUMBSpellPack.esp'
REWARDS = [  # tree, plugin, topic, choice text old -> new, tome old -> new, the new tome's spell
    ('SunfiresLight', SFL, '000A5C', 'Life Absorption (Rank VI).', 'Aegis (Rank IV).', '12E179:Skyrim.esm', AEGIS, 'Aegis (Rank IV)'),
    ('SunfiresLight', SFL, '000A5A', 'Boon (Rank VI).', 'Boon (Rank V).', None, '12E16E:Skyrim.esm', 'Boon (Rank V)'),
    ('WritingOnTheWall', TWW, '000DC9', 'Fire.', None, '13E3CD:Skyrim.esm', '13E3CE:Skyrim.esm', 'Fireball (Rank III)'),
    ('WritingOnTheWall', TWW, '000DCB', 'Frost.', None, '14485B:Skyrim.esm', '14485C:Skyrim.esm', 'Frostwind (Rank III)'),
    ('WritingOnTheWall', TWW, '000DCD', 'Lightning.', None, '134822:Skyrim.esm', '134821:Skyrim.esm', 'Chain Lightning (Rank III)'),
]
for tree, plugin, topic, text, text2, old, new, spell in REWARDS:
    assert tome(new) == (spell, 'Master', False), tome(new)
    src = one(REF, tree, 'DialogTopics', f'* - {topic}_{plugin}')
    t = read(os.path.join(src, 'RecordData.yaml'))
    assert t.count(f'Value: {text}\n') == 1, topic
    base = os.path.join('DialogTopics', os.path.basename(src))
    save(os.path.join(base, 'RecordData.yaml'), t.replace(f'Value: {text}\n', f'Value: {text2 or text}\n'))
    if old:
        r = one(src, 'Responses', '*.yaml')
        t = read(r)
        assert t.count(f'Name: Tome\n      Object: {old}\n') == 1, topic
        save(os.path.join(base, 'Responses', os.path.basename(r)), t.replace(f'Object: {old}\n', f'Object: {new}\n'))
    print(f'{text} -> {spell}')

# --- Isra's own door ----------------------------------------------------------------------------------------------
MARKET, SHOP = '0813CC_Skyrim.esm', f'000800_{THM}'
DOOR, SIGN, SHOP_DOOR = f'000800:{ME}', f'000801:{ME}', f'000801:{THM}'
# on the inner face of the stall's north wall 0CC00D (measured on its mesh, enderal-mods tools/cell-render), 128 wide
POS, ROT = '2350, 1569, -370.44235', '0, 0, 2.841'
ARRIVE = '2369, 1508, -370.44235'          # 64 units out, facing the market side of the stall
SIGN_POS = '2350, 1569, -248'
ph = glob.glob(os.path.join(REF, 'PathlessHandLive', 'Cells', '*', '*', f'* - {MARKET}', 'RecordData.yaml'))[0]
thm = {k: glob.glob(os.path.join(REF, 'HollowMan', 'Cells', '*', '*', f'* - {k}', 'RecordData.yaml'))[0] for k in (MARKET, SHOP)}


def rel(p, tree):
    return os.path.relpath(p, os.path.join(REF, tree))


def header(t):
    return re.split(r'^(?:NavigationMeshes|Persistent|Temporary):', t, flags=re.M)[0]


stall = read(thm[MARKET])
m = re.search(r'TeleportDestination:\n    Door: ' + re.escape(SHOP_DOOR) + r'\n(    Position: .+\n    Rotation: .+\n)', stall)
assert m and f'FormKey: 000D40:{THM}' in stall
head = header(read(ph)).replace('IsCompressed: True\n', '').replace('MajorRecordFlagsRaw: 262144\n', '')
head = head.replace('SkyrimMajorRecordFlags:\n- Compressed\n', '')
save(rel(ph, 'PathlessHandLive'), head + f'''Persistent:
- MutagenObjectType: PlacedObject
  FormKey: {DOOR}
  MajorRecordFlagsRaw: 1024
  EditorID: ZMT_IsraDoorREF
  SkyrimMajorRecordFlags:
  - 0x400
  Base: 04D6ED:Skyrim.esm
  TeleportDestination:
    Door: {SHOP_DOOR}
{m.group(1)}  Placement:
    Position: {POS}
    Rotation: {ROT}
Temporary:
- MutagenObjectType: PlacedObject
  FormKey: {SIGN}
  EditorID: ZMT_IsraClosedSignREF
  Base: 06C75C:Skyrim.esm
  EnableParent:
    Reference: 000D40:{THM}
    Unknown: 0x000000
  Placement:
    Position: {SIGN_POS}
    Rotation: {ROT}
''')
shop = read(thm[SHOP])
b = re.search(r'^- MutagenObjectType: PlacedObject\n  FormKey: ' + re.escape(SHOP_DOOR) + r'\n(?:  .*\n)+', shop, re.M).group(0)
b2, n = re.subn(r'    Door: 0CC545:Skyrim\.esm\n    Position: .+\n    Rotation: .+\n',
                f'    Door: {DOOR}\n    Position: {ARRIVE}\n    Rotation: {ROT}\n', b)
assert n == 1
save(rel(thm[SHOP], 'HollowMan'), header(shop) + 'Persistent:\n' + b2)
for tree, p in (('PathlessHandLive', ph), ('HollowMan', thm[SHOP])):
    sub = os.path.dirname(os.path.dirname(p))
    for d in (sub, os.path.dirname(sub), os.path.dirname(os.path.dirname(sub))):
        g = os.path.join(d, 'GroupRecordData.yaml')
        save(rel(g, tree), read(g))
print(f"Isra's door {DOOR} <-> {SHOP_DOOR}, sign {SIGN}")
