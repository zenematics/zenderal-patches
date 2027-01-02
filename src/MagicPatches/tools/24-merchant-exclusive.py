#!/usr/bin/env python3
"""Master Light Magic tomes are Sunwright's alone, after his quest (curator, 2026-12-05).

The Sunfire's Light locks Sunwright's Master list (_SFL_Sunwright_MasterTomes 000A07) behind a none-chance global
until his quest is done; Master Tomes Patch tools/01 puts every Master Light Magic spell the list makes obtainable into it. This step takes
those tomes out of every other source, so the quest is the only way to them:

  - every leveled list this plugin writes (the trader lists _00ETraderSpellBooksLevelB-D, Emberlord's three, the four
    _00E_SpellBooksLoot lists, ZP_Apoc_Tomes_R### and the rest): edited in place, so run this after 04, 08, 15-23;
  - Triumvirate's Cleric/Druid/Shaman _100_Restoration tome lists (Mass Immortality, Spirit of the Sun, Shield of Awe;
    one tome each, they fed Torius): Triumvirate's records (the Enderal conversion's, same filename) minus the tome;
  - Legendary Enemies Enhanced's reward lists LEE_RewardSpellTome_L01-L40, which its script hands out on a legendary
    kill: NOT written here. src/LegendaryEnemiesTomeFix owns them and loads right after LEE; it reads
    exclusive-tomes.json, which this step writes. Rerun its tools/01 whenever that file changes.

Left alone on purpose (none reaches a player): the Phasmalist apparition book/spell FormList (a parallel index list a
script reads; removing an entry shifts every spell after it) and the apparitions' own hidden inventories, SureAI's test
container, Kata's cheat FormList, Prophecy's TVR_Tomes_Litem_All (in no merchant list; Prophecy owns it) and
Apocalypse's FormLists, ritual lists and unplaced school chests. The website's importer (zen-site-v1) traces every
source and shows these tomes as Sunwright-only.

Mystic Wind is not in the set: it is an Apprentice spell (since Apocalypse 10.4.1 its half-cost perk says so too).
"""
import glob
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
REF = os.path.join(ROOT, 'reference', 'mods')
ESP = os.path.join(ROOT, 'src', 'MagicPatches', 'MagicPatchesESP')
LI = os.path.join(ESP, 'LeveledItems')
SFL, KSP, APO = "Master Tomes - Sunfire's Light.esp", 'KataPUMBSpellPack.esp', 'Apocalypse - Magic of Skyrim.esp'
TVR, FS = 'Triumvirate - Mage Archetypes.esp', 'Enderal - Forgotten Stories.esm'
ME = 'Zenderal - Magic Patches.esp'
# Each merchant's own list: its exclusive tomes stay there and only there.
KEEPERS = {'Sunwright': f'000A07_{SFL}.yaml', 'Torius': f'000810_{ME}.yaml', 'Gabrielle': f'000811_{ME}.yaml',
           'Sister Envy': f'000812_{ME}.yaml', 'Aurora': f'000813_{ME}.yaml'}

# Sunwright: tome -> spell, every Master Light Magic spell players can get (the website's Light Magic page, 2026-12-05)
SUNWRIGHT = {
    '04623C:Skyrim.esm': 'Blessing of Life (Rank V)', '12E16E:Skyrim.esm': 'Boon (Rank V)',
    '12E171:Skyrim.esm': 'Flash Heal (Rank V)', f'01F0DB:{FS}': 'Second Breath (Rank V)', f'01FEB2:{FS}': 'Elixir (Rank IV)',
    f'00D23D:{KSP}': 'Aegis (Rank IV)', f'006198:{KSP}': 'Holy Sun Burst (Rank III)',
    f'41EC75:{TVR}': 'Mass Immortality', f'41EC89:{TVR}': 'Spirit of the Sun', f'414A04:{TVR}': 'Shield of Awe',
    f'047343:{APO}': 'Bloodseeker', f'03EB8F:{APO}': 'Breath of Tyr', f'03EB90:{APO}': 'Circle of Death',
    f'03EB92:{APO}': 'Dust To Dust', f'03EB93:{APO}': 'Infinite Light', f'03EB94:{APO}': "King's Heart",
    f'089711:{APO}': "Life's Finale", f'05E218:{APO}': "Malphas' Wrath", f'089710:{APO}': 'Transcendence',
    f'03EB91:{APO}': 'Worm Shroud',
}
# lists of other plugins to override: (reference tree, FormKey hex, plugin, tomes expected in it)
FOREIGN = [
    ('TriumvirateEnderalPatch', '43820D', TVR, 1), ('TriumvirateEnderalPatch', '43821C', TVR, 1),
    ('TriumvirateEnderalPatch', '4381E0', TVR, 1),
    # Master Mentalism, now Gabrielle's: Chase the Horizon and Sacred Hearth (fed Torius), Night Gate (fed Sister Envy)
    ('TriumvirateEnderalPatch', '438212', TVR, 1), ('TriumvirateEnderalPatch', '4381D3', TVR, 1),
    ('TriumvirateEnderalPatch', '4381ED', TVR, 1),
    # Master Psionics, now Sister Envy's: Exodus (Cleric) and Decrepify (Warlock, fed Aurora Leklerk)
    ('TriumvirateEnderalPatch', '438208', TVR, 1), ('TriumvirateEnderalPatch', '4381FE', TVR, 1),
    # Master Entropy, now Aurora's: Draining Mist (Shadow, fed Sister Envy), Hurl Into Sinistra (Warlock); and the two
    # Myths and Legends reward-chest tomes, Call the Glacier Hound (Druid) and Summon Sun Fylgja (Shaman)
    ('TriumvirateEnderalPatch', '4381EE', TVR, 1), ('TriumvirateEnderalPatch', '4381FA', TVR, 1),
    ('TriumvirateEnderalPatch', '438217', TVR, 1), ('TriumvirateEnderalPatch', '4381DF', TVR, 1),
    # the Undercity Shrouded Mage's hook (Apocalypse's record wins it): Grave Curse IV
    ('Apocalypse', '0302F0', FS, 1),
]
# lists appended to a FOREIGN list once it is rebuilt: the Undercity Shrouded Mage's always-stocked tomes (tools/23)
APPEND = {'0302F0': f'000818:{ME}'}
# containers of other plugins to override the same way: (reference tree, FormKey hex, plugin, tomes expected in it)
FOREIGN_CONT = [
    # Triumvirate 2.0's Cleric Psionics stash in the Sun Temple's secret vault (FSSuntempleYeroCave): Exodus out, the
    # other four tomes and the note stay
    ('TriumvirateEnderalPatch', '4C0D60', TVR, 1),
]
ITEM = re.compile(r'^- Item:\r?\n    Item: (.+?)\r?\n(?:    Count: .*\r?\n)?', re.M)
ENTRY = re.compile(r'^- Data:\r?\n(?:    .*\r?\n)+', re.M)


def read(p):
    return open(p, encoding='utf-8', newline='').read()


def strip(t):
    """Drop every entry naming an exclusive tome; returns (text, removed)."""
    gone = [m for m in ENTRY.finditer(t)
            if re.search(r'Reference: (.+?)\r?$', m.group(0), re.M).group(1) in EXCLUSIVE]
    for m in reversed(gone):
        t = t[:m.start()] + t[m.end():]
    if gone and not ENTRY.search(t):
        t = re.sub(r'^Entries:\r?\n', '', t, flags=re.M)
    return t, len(gone)


def save(path, t):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(t)


# Sunwright's Master list (Master Tomes Patch tools/01) must hold every one of his.
sun = read(glob.glob(os.path.join(ROOT, 'src', 'MasterTomesPatch', 'MasterTomesPatchESP', 'LeveledItems',
                                  f'* - {KEEPERS["Sunwright"]}'))[0])
missing = [n for fk, n in SUNWRIGHT.items() if f'Reference: {fk}' not in sun]
assert not missing, f'not in Sunwright\'s Master list, rerun Master Tomes Patch tools/01: {missing}'
# Torius (tools/19): his Master Elementalism tomes are ZP_Torius_ElementalismTomes' Level-15 entries.
tor = read(glob.glob(os.path.join(LI, f'* - {KEEPERS["Torius"]}'))[0])
TORIUS = {m.group(1): 'Master Elementalism' for m in re.finditer(r'Level: 15\r?\n    Reference: (.+?)\r?$', tor, re.M)}
assert len(TORIUS) == 22, f'{len(TORIUS)} Master tomes in Torius\' list, rerun tools/19'
# Not sold anywhere (curator, 2026-12-05): each only on the one enemy that carries it, whose NPC record we leave alone.
ENEMY_ONLY = {'134821:Skyrim.esm': 'Chain Lightning (Rank III)',    # Myths and Legends VI's Seeker DLC2EncSeeker01
              '13E3CE:Skyrim.esm': 'Fireball (Rank III)'}           # EGO's dragon _40E_Drache 127B47
# The Myths and Legends quest creatures' themed tomes, given to them by SPID (MYTHS_INI below).
MYTHS = {f'03C530:{APO}': 'Thrumming Stone', f'05F257:{APO}': 'Battletide', f'047345:{APO}': 'Volcano',
         f'03C52B:{APO}': 'Acceleration Rune', f'03C52D:{APO}': 'Wind Running'}
ENEMY_ONLY.update(MYTHS)
MYTHS_INI = os.path.join(ROOT, 'src', 'MagicPatches', 'spid', 'Zenderal - Myths and Legends Tomes_DISTR.ini')
spid = {f'{int(h, 16):06X}:{pl}' for h, pl in re.findall(r'^Item = 0x([0-9A-F]+)~([^|]+)\|', read(MYTHS_INI), re.M)}
assert spid == set(MYTHS), (spid, set(MYTHS))
assert not set(ENEMY_ONLY) & set(TORIUS) and not any(f'Reference: {fk}' in tor for fk in ENEMY_ONLY)
# Gabrielle (tools/20): her Master Mentalism tomes are ZP_Gabrielle_MentalismTomes' Level-15 entries.
gab = read(glob.glob(os.path.join(LI, f'* - {KEEPERS["Gabrielle"]}'))[0])
GABRIELLE = {m.group(1): 'Master Mentalism' for m in re.finditer(r'Level: 15\r?\n    Reference: (.+?)\r?$', gab, re.M)}
assert len(GABRIELLE) == 19, f'{len(GABRIELLE)} Master tomes in Gabrielle\' list, rerun tools/20'
assert not any(f'Reference: {fk}' in gab for fk in ENEMY_ONLY)
# Sister Envy (tools/21): her Master Psionics tomes are ZP_SisterEnvy_PsionicsTomes' Level-15 entries.
envy = read(glob.glob(os.path.join(LI, f'* - {KEEPERS["Sister Envy"]}'))[0])
ENVY = {m.group(1): 'Master Psionics' for m in re.finditer(r'Level: 15\r?\n    Reference: (.+?)\r?$', envy, re.M)}
assert len(ENVY) == 18, f'{len(ENVY)} Master tomes in Sister Envy\'s list, rerun tools/21'
assert not any(f'Reference: {fk}' in envy for fk in ENEMY_ONLY)
# Aurora (tools/22): her Master Entropy tomes are ZP_Aurora_EntropyTomes' Level-15 entries.
aur = read(glob.glob(os.path.join(LI, f'* - {KEEPERS["Aurora"]}'))[0])
AURORA = {m.group(1): 'Master Entropy' for m in re.finditer(r'Level: 15\r?\n    Reference: (.+?)\r?$', aur, re.M)}
assert len(AURORA) == 28, f'{len(AURORA)} Master tomes in Aurora\'s list, rerun tools/22'
# Master Entropy kept off every list and out of Aurora's (tools/22): Summon Gargoyle Guardian, carried by Gargoyles in
# Enderal's boss; Call the Glacier Hound and Summon Sun Fylgja, the Myths and Legends reward chest's (Prophecy owns
# that chest, _00E_NQ29_BossChest 14BECE, and it is never written here).
ENEMY_ONLY.update({'000874:GargoylesInEnderal.esp': 'Summon Gargoyle Guardian',
                   f'41EC84:{TVR}': 'Call the Glacier Hound', f'414A09:{TVR}': 'Summon Sun Fylgja'})
assert not any(f'Reference: {fk}' in aur for fk in ENEMY_ONLY)
EXCLUSIVE = {**SUNWRIGHT, **TORIUS, **GABRIELLE, **ENVY, **AURORA, **ENEMY_ONLY}
assert len(EXCLUSIVE) == len(SUNWRIGHT) + len(TORIUS) + len(GABRIELLE) + len(ENVY) + len(AURORA) + len(ENEMY_ONLY)

# read by src/LegendaryEnemiesTomeFix/tools/01-build-tome-fix.py
save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'exclusive-tomes.json'),
     json.dumps(dict(sorted(EXCLUSIVE.items())), indent=1, ensure_ascii=False) + '\n')

total = 0
for p in sorted(glob.glob(os.path.join(LI, '*.yaml'))):
    if any(p.endswith(k) for k in KEEPERS.values()) or any(f' - {h}_{pl}.yaml' in p for _, h, pl, _ in FOREIGN):
        continue                                # keepers stay whole; foreign lists are rebuilt below
    t, n = strip(read(p))
    if n:
        save(p, t)
        total += n
        print(f'{os.path.basename(p)[:-5]}: -{n}')
for tree, hexid, plugin, want in FOREIGN:
    src = glob.glob(os.path.join(REF, tree, 'LeveledItems', f'* - {hexid}_{plugin}.yaml'))
    assert len(src) == 1, (tree, hexid, src)
    out = os.path.join(LI, os.path.basename(src[0]))
    if os.path.exists(out):                     # already ours from an earlier run: start over from the reference copy
        os.remove(out)
    t, n = strip(read(src[0]))
    assert n == want, (hexid, n, want)
    if hexid in APPEND:
        e = '\r\n' if '\r\n' in t else '\n'
        assert 'Entries:' in t and APPEND[hexid] not in t
        t = t.rstrip('\r\n') + e + f'- Data:{e}    Level: 1{e}    Reference: {APPEND[hexid]}{e}    Count: 1{e}'
    save(out, t)
    total += n
    print(f'{os.path.basename(out)[:-5]}: -{n} (new override)')
for tree, hexid, plugin, want in FOREIGN_CONT:
    src = glob.glob(os.path.join(REF, tree, 'Containers', f'* - {hexid}_{plugin}.yaml'))
    assert len(src) == 1, (tree, hexid, src)
    t = read(src[0])
    gone = [m for m in ITEM.finditer(t) if m.group(1) in EXCLUSIVE]
    assert len(gone) == want, (hexid, len(gone), want)
    for m in reversed(gone):
        t = t[:m.start()] + t[m.end():]
    os.makedirs(os.path.join(ESP, 'Containers'), exist_ok=True)
    save(os.path.join(ESP, 'Containers', os.path.basename(src[0])), t)
    total += want
    print(f'{os.path.basename(src[0])[:-5]}: -{want} (new override)')
assert total, 'nothing to take out: rerun 04, 08, 15, 16, 17, 18, 19, 20, 21, 22 and 23 first'

# No other list this plugin writes may still name one.
for p in glob.glob(os.path.join(ESP, '**', '*.yaml'), recursive=True):
    if any(p.endswith(k) for k in KEEPERS.values()) or os.sep + 'Books' + os.sep in p:
        continue
    t = read(p)
    if 'Entries:' in t or 'Items:' in t:
        left = [n for fk, n in EXCLUSIVE.items() if re.search(rf'(Reference|Item): {re.escape(fk)}\r?$', t, re.M)]
        assert not left, (os.path.basename(p), left)
print(f'{total} entries taken out; {len(SUNWRIGHT)} tomes only at Sunwright, {len(TORIUS)} only at Torius, {len(GABRIELLE)} only at Gabrielle, {len(ENVY)} only at Sister Envy, {len(AURORA)} only at Aurora, {len(ENEMY_ONLY)} only on enemies')
