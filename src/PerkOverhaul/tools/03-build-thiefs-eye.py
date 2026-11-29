"""Infiltrator: Pickpocket (069D39) gets Ordinator's Thief's Eye + Crime Wave (curator, 2026-11-20).

Entering a town (location, or a parent, with Enderal's town keywords 02EAA6 / 01E9FC) marks one random citizen
with Enderal's gold quest shader for 300 s; they carry gold, a jewel and (Pickpocket 40+) a gem, scaled by the
player's Pickpocket skill. Robbing or talking to the mark marks another one, up to 4 more. Once every 12-60
in-game hours. Untaken valuables are removed when a mark expires.

The PERK is not touched: quest ZEN_PO_ThiefsEye (807, start game enabled) checks HasPerk itself. Writes:
  807      QUST ZEN_PO_ThiefsEye (aliases Player, Mark, PreviousMark; scripts ZEN_PO_ThiefsEye*)
  808-80B  FLST ZEN_PO_ThiefsEyeJewels1-4  = EGO's 01E-04E_Schmuckstck, flattened, gold dropped
  80C-80D  FLST ZEN_PO_ThiefsEyeGems1-2    = EGO's 02E/03E_Edelsteine, flattened, gold dropped
  069D85   MESG Pickpocket card (EGO's record, text appended)

Run from the repo root: python -I src/PerkOverhaul/tools/03-build-thiefs-eye.py
"""
import glob
import os
import re
import sys

EGO = 'reference/mods/EGO'
BASE = 'reference/base/Skyrim'
OUT = 'src/PerkOverhaul/PerkOverhaulESP'
MOD = 'Zenderal - Perk Overhaul.esp'
EGO_ESP = 'Enderal SE - Gameplay Overhaul.esp'
GOLD = '00000F:Skyrim.esm'

QUEST = f'000807:{MOD}'
JEWEL_LISTS = [('ZEN_PO_ThiefsEyeJewels1', '000808', '04C981'), ('ZEN_PO_ThiefsEyeJewels2', '000809', '0E1222'),
               ('ZEN_PO_ThiefsEyeJewels3', '00080A', '0EB494'), ('ZEN_PO_ThiefsEyeJewels4', '00080B', '148759')]
GEM_LISTS = [('ZEN_PO_ThiefsEyeGems1', '00080C', '085669'), ('ZEN_PO_ThiefsEyeGems2', '00080D', '085676')]

PICKPOCKET_MESG = '069D85'
OLD_TEXT = 'While wearing a melee weapon the chance to be detected by enemies while sneaking is reduced by 12%%.'
NEW_TEXT = (OLD_TEXT + ' When you enter a town, now and then a passer-by catches your eye. A golden glow marks them for '
            '5 minutes, and they carry gold and valuables worth stealing (more with a higher Pickpocket skill). Rob '
            'or speak to the mark and another soon catches your eye, up to 4 more times. This happens at most once '
            'every 12 to 60 hours.')


def lvli_file(fk):
    fid, plugin = fk.split(':')
    if plugin == 'Skyrim.esm':
        cands = [os.path.join(EGO, 'LeveledItems'), os.path.join(BASE, 'LeveledItems')]
    elif plugin == EGO_ESP:
        cands = [os.path.join(EGO, 'LeveledItems')]
    else:
        return None
    for d in cands:
        hits = glob.glob(os.path.join(d, f'* - {fid}_{plugin}.yaml'))
        if hits:
            return hits[0]
    return None


def flatten(fk, seen=None):
    seen = seen if seen is not None else set()
    path = lvli_file(fk)
    if not path:
        return [fk]
    if fk in seen:
        return []
    seen.add(fk)
    out = []
    for ref in re.findall(r'Reference: (.+?)\r?$', open(path, encoding='utf-8').read(), re.M):
        out += flatten(ref, seen)
    return out


def leaves(lvli_id):
    if not lvli_file(f'{lvli_id}:Skyrim.esm', ).startswith(EGO):
        sys.exit(f'{lvli_id}: EGO does not win it any more, recheck the scan')
    items = []
    for fk in flatten(f'{lvli_id}:Skyrim.esm'):
        if fk != GOLD and fk not in items:
            items.append(fk)
    if not items:
        sys.exit(f'{lvli_id}: no items')
    return items


def write(rel, text):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='').write(text.replace('\n', '\r\n'))


def obj(name, fk):
    return (f'    - MutagenObjectType: ScriptObjectProperty\n      Name: {name}\n      Object: {fk}\n')


def alias_binding(index, script, slot=None):
    t = (f'  - Property:\n      Name: \'\'\n      Object: {QUEST}\n      Alias: {index}\n'
         f'    Scripts:\n    - Name: {script}\n      Properties:\n'
         f'      - MutagenObjectType: ScriptObjectProperty\n        Name: Owner\n        Object: {QUEST}\n')
    if slot is not None:
        t += f'      - MutagenObjectType: ScriptIntProperty\n        Name: Slot\n        Data: {slot}\n'
    return t


def quest():
    jewels = ''.join(f'      - Name: \'\'\n        Object: {fid}:{MOD}\n' for _, fid, _ in JEWEL_LISTS)
    return (f'FormKey: {QUEST}\n'
            'EditorID: ZEN_PO_ThiefsEye\n'
            'VirtualMachineAdapter:\n  Scripts:\n  - Name: ZEN_PO_ThiefsEyeSC\n    Properties:\n'
            + obj('PlayerRef', '000014:Skyrim.esm')
            + obj('PickpocketPerk', '069D39:Skyrim.esm')
            + obj('TownKeywordA', '02EAA6:Enderal - Forgotten Stories.esm')
            + obj('TownKeywordB', '01E9FC:Enderal - Forgotten Stories.esm')
            + obj('ActorTypeNPC', '013794:Skyrim.esm')
            + obj('MarkShader', '074B0B:Skyrim.esm')
            + obj('Gold', GOLD)
            + '    - MutagenObjectType: ScriptObjectListProperty\n      Name: JewelTiers\n      Objects:\n' + jewels
            + obj('GemsLow', f'{GEM_LISTS[0][1]}:{MOD}')
            + obj('GemsHigh', f'{GEM_LISTS[1][1]}:{MOD}')
            + '    - MutagenObjectType: ScriptObjectProperty\n      Name: MarkAlias\n'
            f'      Object: {QUEST}\n      Alias: 1\n'
            '    - MutagenObjectType: ScriptObjectProperty\n      Name: PrevAlias\n'
            f'      Object: {QUEST}\n      Alias: 2\n'
            "  FileName: ''\n  Aliases:\n"
            + alias_binding(0, 'ZEN_PO_ThiefsEyePlayerSC')
            + alias_binding(1, 'ZEN_PO_ThiefsEyeMarkSC', 0)
            + alias_binding(2, 'ZEN_PO_ThiefsEyeMarkSC', 1)
            + 'Flags:\n- StartGameEnabled\n'
            'Priority: 20\n'
            'NextAliasID: 3\n'
            'Aliases:\n'
            '- ID: 0\n  Name: Player\n  Flags: []\n  ForcedReference: 000014:Skyrim.esm\n  VoiceTypes: Null\n'
            '- ID: 1\n  Name: Mark\n  Flags:\n  - Optional\n  VoiceTypes: Null\n'
            '- ID: 2\n  Name: PreviousMark\n  Flags:\n  - Optional\n  VoiceTypes: Null\n')


def main():
    for edid, fid, lvli in JEWEL_LISTS + GEM_LISTS:
        items = leaves(lvli)
        write(f'FormLists/{edid} - {fid}_{MOD}.yaml',
              f'FormKey: {fid}:{MOD}\nEditorID: {edid}\nItems:\n' + ''.join(f'- {i}\n' for i in items))
        print(f'FLST {fid} {edid}: {len(items)} items from {lvli}')
    write(f'Quests/ZEN_PO_ThiefsEye - 000807_{MOD}.yaml', quest())
    print('QUST 000807 ZEN_PO_ThiefsEye')
    src = glob.glob(os.path.join(EGO, 'Messages', f'* - {PICKPOCKET_MESG}_Skyrim.esm.yaml'))
    if len(src) != 1:
        sys.exit('Pickpocket MESG not found in EGO')
    text = open(src[0], encoding='utf-8', newline='').read().replace('\r\n', '\n')
    head, sep, rest = text.partition('\nName:')
    if head.count(OLD_TEXT) != 1:
        sys.exit(f'MESG {PICKPOCKET_MESG}: old text matched {head.count(OLD_TEXT)}x')
    write(os.path.join('Messages', os.path.basename(src[0])), head.replace(OLD_TEXT, NEW_TEXT) + sep + rest)
    print(f'MESG {PICKPOCKET_MESG}: text appended')


if __name__ == '__main__':
    main()
