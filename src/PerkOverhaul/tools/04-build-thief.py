"""Infiltrator / Trickster thief round (curator, 2026-11-20): ten Ordinator add-ons on Enderal's thief perks.

  Swindler        069D36  + Cutpurse (keys/jewellery +25 pickpocket) + Brotherhood Cocktail (planted poisons apply)
  Bloodlust       069D38  + On the Run (after a pickpocket: sneak skill +200, speed +25% for 10 s; script-cast)
  Pickpocket      069D39  + Right Behind You (sneak +30 within 320 units of the detector, +15 within 640)
  W. of Shadows   069D3C  + Death's Emperor (cursed coin: x2 damage + crit damage on whoever carries it)
                          + Doomed to Plunder (100-300 gold when they die)
  Silent Feet     069D37  + Fog of War (sneak +15 vs those fighting you, +30 vs those fighting someone else)
  Roll            069D35  + Dodge Roll (1 s no damage/spells) + Dynamic Entry (x1.5 weapon damage 3 s); script-cast
  Fence           069D34  + Lawless World (daily: non-violent bounties shrink by Pickpocket/2 percent); script
  Knife Thrust    069D30  + Backstab (daggers from behind x1.25 damage + crit damage)
  Expert Locksmith 069CD7 + Locksmith (SetLockpickStartingArc 25)
  Master Thief    069CEF  + Seen This Before (Activate choice "Bypass Lock" on Expert-or-easier locks; fragment)

Entry points and conditions are Ordinator's (reference/mods/Ordinator), minus its rank/perk gates. PERKs are the
winning records (EGO, else base Enderal) copied verbatim with entries appended; MESG texts appended. Three MESGs
(069D85, 069D73, 069D78) are already ours (tools/01, tools/03): RUN ORDER 01 -> 02 -> 03 -> 04.

Run from the repo root: python -I src/PerkOverhaul/tools/04-build-thief.py
"""
import glob
import os
import re
import sys

EGO = 'reference/mods/EGO'
BASE = 'reference/base/Skyrim'
FS = 'reference/base/EnderalFS'
OUT = 'src/PerkOverhaul/PerkOverhaulESP'
MOD = 'Zenderal - Perk Overhaul.esp'
P = 'Skyrim.esm'


def fk(n):
    return f'{n:06X}:{MOD}'


DODGE_SP, DODGE_ME, DODGE_PK = fk(0x80E), fk(0x80F), fk(0x810)
ENTRY_SP, ENTRY_ME, ENTRY_PK = fk(0x811), fk(0x812), fk(0x813)
RUN_SP, RUN_ME, RUN_PK, RUN_CW = fk(0x814), fk(0x815), fk(0x816), fk(0x817)
COIN, PLUNDER = fk(0x818), fk(0x819)
QUEST, CRIME_FLST = fk(0x81A), fk(0x81B)
GOLD = '00000F:Skyrim.esm'


def cond(data, op=None, value=None, orflag=False, extra=''):
    t = '    - MutagenObjectType: ConditionFloat\n'
    if op:
        t += f'      CompareOperator: {op}\n'
    if orflag:
        t += '      Flags:\n      - OR\n'
    t += f'      Data:\n        MutagenObjectType: {data}\n' + extra
    if value is not None:
        t += f'      ComparisonValue: {value}\n'
    return t


def tab(index, conds):
    return (f'  - RunOnTabIndex: {index}\n    Conditions:\n' if index else '  - Conditions:\n') + conds


def entry(ep, tabs, mod, value, tabs_conds=''):
    t = '- MutagenObjectType: PerkEntryPointModifyValue\n'
    if tabs_conds:
        t += '  Conditions:\n' + tabs_conds
    if ep:
        t += f'  EntryPoint: {ep}\n'
    t += f'  PerkConditionTabCount: {tabs}\n'
    if mod:
        t += f'  Modification: {mod}\n'
    return t + f'  Value: {value}\n'


def dist(op, v):
    return cond('GetDistanceConditionData', op, v, extra='        Target: 000014:Skyrim.esm\n')


BEHIND = (cond('GetHeadingAngleConditionData', 'GreaterThanOrEqualTo', 135, True,
               '        Target: 000014:Skyrim.esm\n')
          + cond('GetHeadingAngleConditionData', 'LessThanOrEqualTo', -135,
                 extra='        Target: 000014:Skyrim.esm\n'))
DAGGER = cond('HasKeywordConditionData', value=1, extra='        Keyword: 01E713:Skyrim.esm\n')
HAS_COIN = cond('GetItemCountConditionData', 'GreaterThanOrEqualTo', 1, extra=f'        ItemOrList: {COIN}\n')
# The inventory's damage preview runs these entries with the player as the target, and the player carries the coin:
# without this the shown damage doubled (tester report 2026-12-09).
NOT_PLAYER = cond('GetIsReferenceConditionData', extra='        Target: 000014:Skyrim.esm\n')

PERK_ENTRIES = {
    # Cutpurse + Brotherhood Cocktail
    '069D36': entry('ModPickpocketChance', 3, 'Add', 25, tab(2,
                    cond('HasKeywordConditionData', value=1, orflag=True, extra='        Keyword: 0914EF:Skyrim.esm\n')
                    + cond('HasKeywordConditionData', value=1, extra='        Keyword: 08F95A:Skyrim.esm\n')))
              + entry('ShouldApplyPlacedItem', 3, None, 1, tab(2, cond('IsPoisonConditionData', value=1))),
    # Right Behind You
    '069D39': entry('ModDetectionSneakSkill', 2, 'Add', 30, tab(1, dist('LessThan', 320)))
              + entry('ModDetectionSneakSkill', 2, 'Add', 15,
                      tab(1, dist('GreaterThanOrEqualTo', 320) + dist('LessThan', 640))),
    # Fog of War
    '069D37': entry('ModDetectionSneakSkill', 2, 'Add', 15, tab(1,
                    cond('IsInCombatConditionData', value=1)
                    + cond('GetCombatTargetHasKeywordConditionData', value=1,
                           extra='        Keyword: 099306:Skyrim.esm\n')))
              + entry('ModDetectionSneakSkill', 2, 'Add', 30, tab(1,
                      cond('IsInCombatConditionData', value=1)
                      + cond('GetCombatTargetHasKeywordConditionData', extra='        Keyword: 099306:Skyrim.esm\n'))),
    # Death's Emperor + Doomed to Plunder
    '069D3C': entry(None, 3, 'Multiply', 2, tab(2, HAS_COIN + NOT_PLAYER))
              + entry('CalculateMyCriticalHitDamage', 3, 'Multiply', 2, tab(2, HAS_COIN + NOT_PLAYER))
              + ('- MutagenObjectType: PerkEntryPointAddLeveledItem\n  Conditions:\n' + tab(1, HAS_COIN)
                 + f'  EntryPoint: AddLeveledListOnDeath\n  PerkConditionTabCount: 2\n  Item: {PLUNDER}\n'),
    # Backstab
    '069D30': entry(None, 3, 'Multiply', 1.25, tab(1, DAGGER) + tab(2, BEHIND))
              + entry('CalculateMyCriticalHitDamage', 3, 'Multiply', 1.25, tab(1, DAGGER) + tab(2, BEHIND)),
    # Locksmith
    '069CD7': entry('SetLockpickStartingArc', 1, None, 25),
    # Seen This Before (fragment 0; Ordinator's exact shape)
    '069CEF': ('- MutagenObjectType: PerkEntryPointAddActivateChoice\n  Conditions:\n'
               + tab(1, cond('GetLockedConditionData', value=1)
                     + cond('GetLockLevelConditionData', 'LessThanOrEqualTo', 75))
               + '  ButtonLabel:\n    TargetLanguage: English\n    Value: Bypass Lock\n'
               '  EntryPoint: Activate\n  PerkConditionTabCount: 2\n'),
}
SEEN_FRAGMENT = 'PRKF_ZEN_PO_SeenThisBefore_00069CEF'
SEEN_VMAD = (f'VirtualMachineAdapter:\n  Scripts:\n  - Name: {SEEN_FRAGMENT}\n  ScriptFragments:\n'
             f'    FileName: {SEEN_FRAGMENT}\n    Fragments:\n    - Unknown2: 1\n'
             f'      ScriptName: {SEEN_FRAGMENT}\n      FragmentName: Fragment_0\n')

# MESGs written by tools/01 (069D73, 069D78) and tools/03 (069D85): edited in place, so rerun those first
EARLIER_TOOLS = {'069D85', '069D73', '069D78'}
# MESG -> (old, new); the rest are copied from EGO / base every run
TEXTS = {
    '069D82': ('Pickpocketing pennies is 25%% easier.',
               'Pickpocketing pennies is 25%% easier. Keys and jewellery are 25%% easier to steal too, and a poison '
               'you slip into the pocket of a target takes effect on them.'),
    '069D84': ('and 35%% with melee weapons.',
               'and 35%% with melee weapons. After you pickpocket someone, sneaking is far more effective and you '
               'move 25%% faster for 10 seconds.'),
    '069D85': ('is reduced by 12%%.',
               'is reduced by 12%%. Sneaking is 15%% more effective within 30 feet of someone and 30%% within 15 '
               'feet.'),
    '069D83': ('You move 60%% more quietly if you sneak.',
               'You move 60%% more quietly if you sneak. Sneaking is 15%% more effective against enemies fighting '
               'you, and 30%% against enemies fighting someone else.'),
    '069D89': ('You also can steal equipped items now.',
               'You also can steal equipped items now. A cursed coin appears in your inventory. Slip it into the '
               'pocket of a target and you deal double damage and critical damage to them, and killing them yields '
               '100 to 300 extra gold.'),
    '069D81': ('When you sprint while sneaking you do a forward roll.',
               'When you sprint while sneaking you do a forward roll. For 1 second after a roll, attacks and spells '
               'miss you, and your weapons deal 50%% more damage for 3 seconds.'),
    '069D80': ('Stolen goods now can be sold to every merchant, not only fences.',
               'Stolen goods now can be sold to every merchant, not only fences. Each day, your bounties for '
               'non-violent crimes shrink by half your Pickpocket skill in percent (50%% at 100).'),
    '069D7C': ('Sneak attacks with daggers deal 65%% increased damage.',
               'Sneak attacks with daggers deal 65%% increased damage. Daggers also deal 25%% more damage and '
               'critical damage when you strike a target from behind.'),
    '069D73': ('do 10%% increased damage to creatures with impenetrable armor.',
               'do 10%% increased damage to creatures with impenetrable armor. When you pick a lock, the pick starts '
               'much closer to the opening position.'),
    '069D78': ('(excluding the largest ones)',
               '(excluding the largest ones). You can bypass expert or easier locks without picking them.'),
}


def hidden_perk(fid, edid, name, effects):
    return (f'FormKey: {fid}\nEditorID: {edid}\nName:\n  TargetLanguage: English\n  Value: {name}\n'
            "Description:\n  TargetLanguage: English\n  Value: ''\nNumRanks: 1\nPlayable: True\nHidden: True\n"
            'Effects:\n' + effects)


def mgef(fid, edid, name, archetype, perk=None, script=None, recover=False):
    t = f'FormKey: {fid}\nEditorID: {edid}\n'
    if script:
        t += f'VirtualMachineAdapter:\n  Scripts:\n  - Name: {script}\n'
    t += (f'Name:\n  TargetLanguage: English\n  Value: {name}\nFlags:\n' + ('- Recover\n' if recover else '')
          + '- NoHitEvent\n- NoArea\n- HideInUI\n- NoHitEffect\n'
          f'Archetype:\n  MutagenObjectType: MagicEffectArchetype\n{archetype}'
          'CastType: FireAndForget\nDualCastScale: 1\n')
    if perk:
        t += f'PerkToApply: {perk}\n'
    return t + "CastingSoundLevel: Silent\nSounds: []\nDescription:\n  TargetLanguage: English\n  Value: ''\n"


def spel(fid, edid, name, effects):
    t = (f'FormKey: {fid}\nEditorID: {edid}\nName:\n  TargetLanguage: English\n  Value: {name}\n'
         'EquipmentType: 013F44:Skyrim.esm\n'
         "Description:\n  TargetLanguage: English\n  Value: ''\n"
         'Flags:\n- NoAbsorbOrReflect\n- NoDualCastModification\nCastType: FireAndForget\nTargetType: Self\nEffects:\n')
    for me, mag, dur in effects:
        t += f'- BaseEffect: {me}\n  Data:\n    Magnitude: {mag}\n    Duration: {dur}\n'
    return t


def crime_factions():
    winners = {}
    for root in (BASE, FS, EGO):          # later wins
        for path in glob.glob(os.path.join(root, 'Factions', '*.yaml')):
            m = re.search(r' - ([0-9A-F]{6}_.+)\.yaml$', path)
            fid, plugin = m.group(1).split('_', 1)
            winners[f'{fid}:{plugin}'] = path
    out = [k for k, p in sorted(winners.items())
           if re.search(r'^- TrackCrime\r?$', open(p, encoding='utf-8').read(), re.M)]
    if len(out) != 4:   # Ark, Riverville, Duneville, Undercity
        sys.exit(f'{len(out)} crime factions found, expected 4: recheck')
    return out


def obj(name, value):
    return f'      - MutagenObjectType: ScriptObjectProperty\n        Name: {name}\n        Object: {value}\n'


def quest():
    return (f'FormKey: {QUEST}\nEditorID: ZEN_PO_Thief\n'
            "VirtualMachineAdapter:\n  FileName: ''\n  Aliases:\n"
            f"  - Property:\n      Name: ''\n      Object: {QUEST}\n      Alias: 0\n"
            '    Scripts:\n    - Name: ZEN_PO_ThiefPlayerSC\n      Properties:\n'
            + obj('PlayerRef', '000014:Skyrim.esm')
            + obj('BloodlustPerk', '069D38:Skyrim.esm') + obj('RollPerk', '069D35:Skyrim.esm')
            + obj('ShadowsPerk', '069D3C:Skyrim.esm') + obj('FencePerk', '069D34:Skyrim.esm')
            + obj('OnTheRunSpell', RUN_SP) + obj('DodgeRollSpell', DODGE_SP) + obj('DynamicEntrySpell', ENTRY_SP)
            + obj('CursedCoin', COIN) + obj('CrimeFactions', CRIME_FLST)
            + 'Flags:\n- StartGameEnabled\nPriority: 20\nNextAliasID: 1\nAliases:\n'
            '- Name: Player\n  Flags: []\n  ForcedReference: 000014:Skyrim.esm\n  VoiceTypes: Null\n')


def winner(kind, fid):
    for root in (EGO, BASE):
        hits = glob.glob(os.path.join(root, kind, f'* - {fid}_{P}.yaml'))
        if hits:
            return hits[0]
    sys.exit(f'{kind} {fid} not found')


def write(rel, text):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='').write(text.replace('\n', '\r\n'))


def read(path):
    return open(path, encoding='utf-8', newline='').read().replace('\r\n', '\n')


def main():
    for fid, extra in PERK_ENTRIES.items():
        src = winner('Perks', fid)
        text = read(src)
        if '\nEffects:\n' not in text or not text.endswith('\n'):
            sys.exit(f'{fid}: unexpected shape')
        if 'ZEN_PO' in text or MOD in text:
            sys.exit(f'{fid}: already patched?')
        if fid == '069CEF':
            if 'VirtualMachineAdapter' in text:
                sys.exit('069CEF already has scripts')
            head, sep, rest = text.partition('\nName:')
            text = head + '\n' + SEEN_VMAD.rstrip('\n') + sep + rest
        write(os.path.join('Perks', os.path.basename(src)), text + extra)
        print(f'PERK {fid} ({src.split("/")[1]}): +{extra.count("MutagenObjectType: PerkEntryPoint")} entries')

    for fid, (old, new) in TEXTS.items():
        own = glob.glob(os.path.join(OUT, 'Messages', f'* - {fid}_{P}.yaml')) if fid in EARLIER_TOOLS else []
        src = own[0] if own else winner('Messages', fid)
        text = read(src)
        head, sep, rest = text.partition('\nName:')
        if new in head:
            sys.exit(f'MESG {fid}: already patched (rerun 01/03 first)')
        if head.count(old) != 1:
            sys.exit(f'MESG {fid}: {old!r} matched {head.count(old)}x')
        write(os.path.join('Messages', os.path.basename(src)), head.replace(old, new) + sep + rest)
        print(f'MESG {fid}: text appended ({"ours" if own else src.split("/")[1]})')

    new = {
        f'Perks/ZEN_PO_DodgeRollPerk - 000810_{MOD}.yaml': hidden_perk(DODGE_PK, 'ZEN_PO_DodgeRollPerk', 'Dodge Roll',
            entry('ModIncomingDamage', 3, 'Multiply', 0) + entry('ModIncomingSpellMagnitude', 3, 'Multiply', 0)),
        f'Perks/ZEN_PO_DynamicEntryPerk - 000813_{MOD}.yaml': hidden_perk(ENTRY_PK, 'ZEN_PO_DynamicEntryPerk',
            'Dynamic Entry', entry(None, 3, 'Multiply', 1.5)),
        f'Perks/ZEN_PO_OnTheRunPerk - 000816_{MOD}.yaml': hidden_perk(RUN_PK, 'ZEN_PO_OnTheRunPerk', 'On the Run',
            entry('ModDetectionSneakSkill', 2, 'Add', 200)),
        f'MagicEffects/ZEN_PO_DodgeRollME - 00080F_{MOD}.yaml': mgef(DODGE_ME, 'ZEN_PO_DodgeRollME', 'Dodge Roll',
            '  Type: Script\n', DODGE_PK),
        f'MagicEffects/ZEN_PO_DynamicEntryME - 000812_{MOD}.yaml': mgef(ENTRY_ME, 'ZEN_PO_DynamicEntryME',
            'Dynamic Entry', '  Type: Script\n', ENTRY_PK),
        f'MagicEffects/ZEN_PO_OnTheRunME - 000815_{MOD}.yaml': mgef(RUN_ME, 'ZEN_PO_OnTheRunME', 'On the Run',
            '  Type: ValueModifier\n  ActorValue: SpeedMult\n', RUN_PK, 'ZEN_PO_SpeedRefreshSC', True),
        f'MagicEffects/ZEN_PO_OnTheRunCarryME - 000817_{MOD}.yaml': mgef(RUN_CW, 'ZEN_PO_OnTheRunCarryME',
            'On the Run', '  Type: ValueModifier\n  ActorValue: CarryWeight\n', recover=True),
        f'Spells/ZEN_PO_DodgeRollSp - 00080E_{MOD}.yaml': spel(DODGE_SP, 'ZEN_PO_DodgeRollSp', 'Dodge Roll',
            [(DODGE_ME, 0, 1)]),
        f'Spells/ZEN_PO_DynamicEntrySp - 000811_{MOD}.yaml': spel(ENTRY_SP, 'ZEN_PO_DynamicEntrySp',
            'Dynamic Entry', [(ENTRY_ME, 0, 3)]),
        f'Spells/ZEN_PO_OnTheRunSp - 000814_{MOD}.yaml': spel(RUN_SP, 'ZEN_PO_OnTheRunSp', 'On the Run',
            [(RUN_ME, 25, 10), (RUN_CW, 1, 10)]),
        f'MiscItems/ZEN_PO_CursedCoin - 000818_{MOD}.yaml':
            (f'FormKey: {COIN}\nEditorID: ZEN_PO_CursedCoin\nObjectBounds:\n  First: -2, -2, 0\n'
             '  Second: 2, 2, 0\nName:\n  TargetLanguage: English\n  Value: Cursed Coin\n'
             'Model:\n  File: Clutter\\Coin01.nif\nIcons:\n  LargeIconFilename: Clutter\\Coin01.dds\n'
             'PickUpSound: 03E952:Skyrim.esm\nPutDownSound: 03E955:Skyrim.esm\nValue: 0\nWeight: 0\n'),
        f'LeveledItems/ZEN_PO_DoomedToPlunderGold - 000819_{MOD}.yaml':
            (f'FormKey: {PLUNDER}\nEditorID: ZEN_PO_DoomedToPlunderGold\nEntries:\n'
             + ''.join(f'- Data:\n    Level: 1\n    Reference: {GOLD}\n    Count: {n}\n'
                       for n in (100, 150, 200, 250, 300))),
        f'FormLists/ZEN_PO_CrimeFactions - 00081B_{MOD}.yaml':
            f'FormKey: {CRIME_FLST}\nEditorID: ZEN_PO_CrimeFactions\nItems:\n'
            + ''.join(f'- {f}\n' for f in crime_factions()),
        f'Quests/ZEN_PO_Thief - 00081A_{MOD}.yaml': quest(),
    }
    for rel, text in new.items():
        write(rel, text)
        print(f'new  {rel.split(" - ")[0]}')


if __name__ == '__main__':
    main()
