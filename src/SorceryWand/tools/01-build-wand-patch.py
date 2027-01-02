"""Zenderal - Sorcery Wand: lSmoothl's Hogwarts in Skyrim (Nexus 70654, MO2 mod `Hogwarts in Skyrim`, Dovapotter.esp) balanced
for Enderal WITHOUT touching the mod's files (curator 2026-12-29: "we wouldn't modify Smooth's mod, just make a patch").

Writes three things:
  1. src/SorceryWand/SorceryWandESP/ - Spriggit YAML of `Zenderal - Sorcery Wand.esp` (ESL, masters Dovapotter.esp): overrides
     copied from reference/mods/Dovapotter (the serialized mod) and edited by regex, each edit asserted.
       - the 8 wand WEAPs lose their CastingPassive script (it rescaled every spell by Magicka + Destruction every 10 s, cast
         Protego's spell-reflecting ward for free on every block impact and the time stop on attackPowerStartLeft) and hit for
         WAND_DAMAGE instead of 10 (the Arcane Bladestaff's melee rule);
       - Glacius / Glacius Maxima: the unconditioned 3 s Paralysis effect is replaced by ZP_Wand_Slow (our MGEF 0x800, script
         ZP_WandSlowEffect: SLOW percent off SpeedMult with the InventoryWeight nudge; a gated freeze until 22:40, 'far too strong');
       - Descendo / Deprimo: the scripts that ragdolled the target from 2200 units up are dropped; Descendo is a full stagger
         (magnitude 1, never on a boss), Deprimo its damage + a full stagger push;
       - Levicorpus (everyone within 100 units lifted and slammed) never on a boss; Gelida Tempore's time stop (0.01 x 10 s)
         becomes a Quick Reflexes slow (TIME_STOP); the sprint stagger 50 -> 0.5, the charge shockwave stagger 1 -> 0.5,
         Protego's ward 12 s -> REFLECT_SECONDS, the full-charge damage 125 -> FULL_CHARGE_DAMAGE.
  2. dist/SorceryWand/ - the MO2 overlay mod `Zenderal - Sorcery Wand` (copied there by --deploy):
       - the plugin + Scripts/ZP_WandSlowEffect.pex + ZP_WandBasicRegen.pex (built by the caller: spriggit deserialize + papyrus compile);
       - one OAR user.json per Hogwarts folder: its conditions kept, the Magicka gate raised to our price, and the PRIORITY
         lifted from 91000100+ to WAND_PRIORITY+: Elden Sword Definitive (139333100) and Lothric Fighter (139333200) match a
         sword in the right hand with an empty left and would otherwise override every wand attack clip;
       - SKSE/PayloadInterpreter/Config/Dovapotter.ini under the mod's own file name (MO2 shadows it): only the free FX /
         charge-state casts stay with Payload Interpreter; every priced cast moves to
       - SKSE/Plugins/ZenProphecyRage.wand.json: ZenProphecyRage.dll 1.47.0's second cast table (right-hand casts with Mana
         requirement = cost, Elementalism scaling, a talent gate per tag once the tree has the wand).
  3. --deploy copies dist/SorceryWand into <modsDir>/Zenderal - Sorcery Wand. Ticking it (ABOVE `Hogwarts in Skyrim`) and
     enabling the esp is done in MO2.

    python -I src/SorceryWand/tools/01-build-wand-patch.py [--deploy]
"""
import argparse
import glob
import json
import os
import re
import shutil

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
REF = os.path.join(ROOT, 'reference', 'mods', 'Dovapotter')
ESP_DIR = os.path.join(ROOT, 'src', 'SorceryWand', 'SorceryWandESP')
DIST = os.path.join(ROOT, 'dist', 'SorceryWand')
MOD_NAME = 'Zenderal - Sorcery Wand'
PLUGIN = MOD_NAME + '.esp'
SOURCE_MOD = 'Hogwarts in Skyrim'
DOVA = 'Dovapotter.esp'
OAR_REL = 'meshes/actors/character/animations/OpenAnimationReplacer/Hogwarts in Skyrim'
INI_REL = 'SKSE/PayloadInterpreter/Config/Dovapotter.ini'
DLL_JSON_REL = 'SKSE/Plugins/ZenProphecyRage.wand.json'
SKY = 'Skyrim.esm'

WAND_KEYWORD = '000892'          # 0_WarpTypeMagicWand
WAND_DAMAGE = 5                  # was 10 (the Arcane Bladestaff hits for 5 too: the implement's point is its spells)
SLOW_EFFECT = '000800'           # our MGEF ZP_Wand_Slow (a gated freeze, ZP_Wand_FreezeGate, until 22:40: curator "far too strong")
WARD_ART = '000801'              # our ARTO ZP_Wand_WardBubble: the list's player ward bubble (Levin's Enderal Spell Ward Rework,
                                 # 00SPRESSpellShieldFX 0x815, copied record for record so his plugin is no master; the nif is his)
WARD_SOUNDS = ['- Sound: 03E957:Skyrim.esm', '- Type: Charge\n  Sound: 056622:Skyrim.esm', '- Type: Release\n  Sound: 03F361:Skyrim.esm', '- Type: Ready\n  Sound: 03F363:Skyrim.esm']
# the full-charge tells (curator 22:58: "no visual or audio tell ... hard to gauge if it's fully charged"): the effect each
# Full Charge Loop folder waits for gets a body shader and a sound on top of Smooth's ChargeFx art - MGEF: (EFSH, SNDR)
# 23:10 (curator: the shaders were not noticeable either; 23:45: the charge-up keeps Smooth's own ChargeFx, the cloak marks the FULL charge only, an orb try was dropped - "use the effect for the Flame cloak / Shock cloak / Frost cloak we
# use on the Bladestaffs"): the three element charges wear the Bladestaff cloaks' hit art instead of Smooth's ChargeFx -
# Prophecy's ARTOs 0xBAB-0xBAD (meshes\zenderal\prophecy\bladestaff\cloak<e>.nif, in Patch Collection) copied record for
# record as our 0x802-0x804, so Prophecy is no master. The two charges without an element keep a shader.
CLOAK_ARTS = {'000802': ('fire', 'Cloakfire'), '000803': ('frost', 'Cloakfrost'), '000804': ('shock', 'Cloakshock')}
CHARGE_TELLS = {'00082F': ('000802', None, '08F3F8'),   # fire: the Bladestaff fire cloak art, MAGDestructionFireCharge500
                '000834': ('000803', None, '0FDBB4'),   # ice: frost cloak art, MAGDestructionIcicleCharge300
                '000839': ('000804', None, '03F20C'),   # thunder: shock cloak art, MAGShockChargeSD
                '00086C': (None, '0ABF08', '087588'),   # psychic: AbsorbBlueFXS, MAGIllusionCharge500SD
                '000891': (None, '094162', '056B75')}   # Diabolica (no direction): MagicArmorEbonyFleshFXS, MAGConjurationCharge050
SLOW = (50, 8)                   # Glacius / Glacius Maxima: percent off SpeedMult, seconds (curator: "can be 50% slow"; 00:10: "double the duration", 4 -> 8)
# 00:10 (curator: "have the full charged power attack have a 25% chance to freeze lesser targets (never bosses or enemies higher
# level than you)"): Gelida Tempore's area effect gains a sibling of ours, ZP_Wand_FreezeChance, whose script rolls Chance and
# casts ZP_Wand_FreezeSpell (Smooth's Glacius paralysis 0x80D copied onto a TargetActor spell, FREEZE_SECONDS) on a target that
# is no boss and no higher level than the player. 0x805-0x80E stay retired (the orbs).
FREEZE_CHANCE_EFFECT = '00080F'
FREEZE_SPELL = '000810'
COMBO_GLOBAL = '000812'          # GLOB ZSW_FirstPersonComboStep (0x811 = ZP_Wand_Freeze MGEF)
REFORGE_FIRST_ID = 0x813         # 56 COBJs ZSW_Reforge_* (2027-01-01) -> 0x813-0x84A; next free 0x84B
FREEZE_EFFECT = '000811'
FREEZE_CHANCE = 25
FREEZE_SECONDS = 4
BOSS_KEYWORD = '090CA9'          # ActorTypeBoss (reference/base/Skyrim/Keywords)
TIME_STOP = (0.25, 6)            # Gelida Tempore: SlowTime magnitude, seconds (was 0.01 x 10; Quick Reflexes is 0.15 x 1; 3 s until 2026-12-30: the curator could not tell it ran - now Fan the Hammer's 6 s)
REFLECT_SECONDS = 5              # Protego: was 12
# 23:55 (curator: the full charges "do a little too much damage out of the box, nerf them by 40%, curve them to be better at
# higher Elementalism"): the damage spells the full-charge scripts and hazard cast - not the cast spells the DLL already
# scales - lose 40% of their base and join the Elementalism scale through the wand json's `scaled` list (Rage DLL 1.49.0),
# with a LINEAR curve of their own (power 1.0: 0.15 at Elementalism 1 to 1.0 at 100) where the ordinary casts use the
# staff's power 2 - so they climb faster with the skill. Out of the box (Elementalism ~10) that is ~14 per hostile.
FULL_CHARGE_DAMAGE = 60          # Incendio Ardere / Tonitrus Canere per hostile (125 -> 100 -> 60)
LEVICORPUS_DAMAGE = 30           # LevicorpusDescendoDamage 0x845 per hostile (was 50)
DIABOLICA_HAZARD_DAMAGE = 36     # Diabolicasfire 0x8AE, the Protego Diabolica hazard's spell (was 60)
FULL_CHARGE_POWER = 1.0          # 00:35: unused while WAND_SCALE_STEPS is set (the steps cover every wand spell); kept for a curve fallback
# 00:35 (curator: "the damage of wands needs to be higher, around 25 / 50 / 75 / 100 these breakpoints should see the damage
# curve raise by a decent chunk"): every wand spell's damage (casts AND the full-charge damage spells) is scaled by the
# player's Elementalism through this STEP table instead of the staff's power-2 curve (Rage DLL 1.51.0 `scale.steps`):
# (Elementalism up to, effectiveness). Under 25: 0.30 (the staff's curve gave 0.15 at 8); 25: 0.50; 50: 0.70; 75: 0.85; 100: 1.0.
WAND_SCALE_STEPS = [(24, 0.30), (49, 0.50), (74, 0.70), (99, 0.85), (100, 1.0)]
SCALED_EXTRA = {'000850': 'Incendio Ardere damage', '000851': 'Tonitrus Canere damage', '000845': 'Levicorpus Descendo damage', '0008AE': 'Diabolica hazard fire'}
SPRINT_STAGGER = 0.5             # WindStaggerArea (was 50)
CHARGE_STAGGER = 0.5             # DiabolicaStaggerArea (was 1)
WAND_PRIORITY = 2147470000       # 91000100 -> this; keeps every offset (max 91007000 -> 2147476900, under INT_MAX)
WAND_PRIORITY_BASE = 91000100

# tag -> (FormID, self cast, Mana requirement = cost). The mod's own: 5 / 15 / 35 / 70. Sorcery's rungs (arch-docs/magic,
# Enderal: Paralyze I 105, Paralyze II 180, Blizzard 205; the staff's casts 6-45): a directional power attack 35-45, a charge
# 70-90, a full charge 150. Flipendo stays free (its script gives Magicka back: the wand's light swing).
CASTS = {
    '$Flipendo': ('000802', False, 0),
    '$Stupefy': ('00087D', False, 10),
    '$Descendo': ('00083E', False, 100),     # was 40: a full stagger every swing stun-locked enemies (curator 22:40)
    '$Glacius': ('00080A', False, 45),
    '$Bombarda': ('000803', False, 35),
    '$Verdimillious': ('000814', False, 35),
    '$Deprimo': ('000841', False, 110),      # was 75: the same stagger push, in an area
    '$Glacius_Maxima': ('000811', False, 90),
    '$Bombarda_Maxima': ('000807', False, 70),
    '$Verdimillious_Maxima': ('000815', False, 70),
    '$Levicorpus_Descendo': ('000843', True, 150),
    '$Gelida_Tempore': ('0008B4', True, 150),
    '$Incendio_Ardere': ('000821', True, 150),
    '$Tonitrus_Canere': ('00081B', True, 150),
    '$Reflect': ('000849', True, 60),
    '$Diabolica_C': ('0008B8', True, 30),
    '$Diabolica': ('0008AD', True, 120),
    '$SprintFire': ('0008CF', True, 25),
    '$Charge_1': ('0008A5', True, 0),         # 00:05: the charge START (Smooth's Charge self-buff, free) - only to hang the ward on it
}
# Prophecy's Sorcerer's Wand talents (01-build-trees.py SORC_LATE_NODES_4, fixed IDs 0xC6D-0xC72): the DLL casts a tag only
# with its talent (locked = a plain swing, as the staff's). Root: the light swings + sprint; one talent per element; Protego.
PROPHECY = 'Zenderal - Prophecy.esp'
TALENTS = {'sor19': ('000BC6', 'MistyStep'), 'sor20': ('000C6D', 'SorcerersWand'), 'sor21': ('000C6E', 'Bombarda'), 'sor22': ('000C6F', 'Glacius'),
           'sor23': ('000C70', 'Verdimillious'), 'sor24': ('000C71', 'Descendo'), 'sor25': ('000C72', 'Protego')}
TAG_TALENT = {'$Flipendo': 'sor20', '$Stupefy': 'sor20', '$SprintFire': 'sor20',
              '$Bombarda': 'sor21', '$Bombarda_Maxima': 'sor21', '$Incendio_Ardere': 'sor21',
              '$Glacius': 'sor22', '$Glacius_Maxima': 'sor22', '$Gelida_Tempore': 'sor22',
              '$Verdimillious': 'sor23', '$Verdimillious_Maxima': 'sor23', '$Tonitrus_Canere': 'sor23',
              '$Descendo': 'sor24', '$Deprimo': 'sor24', '$Levicorpus_Descendo': 'sor24',
              '$Reflect': 'sor25', '$Diabolica_C': 'sor25', '$Diabolica': 'sor25', '$Charge_1': 'sor20'}
# The wand's own dodge (the 9 `Dodge *` folders: TDM / non-combat step dodges and the forward roll on Smooth's clips, and the
# `Dodge Shout` whirlwind) needs Misty Step (curator 2026-12-29: "without it, it's just a normal dodge"): a HasPerk condition on
# every dodge folder, so the list's usual dodge plays until the talent is learned.
DODGE_PERK = 'sor19'
# The Base folder (keyword only) carries its own copies of every dodge clip, so gating the ten `Dodge *` folders changed nothing
# (curator 22:20: "Misty Step was never taken" and the wand dodge still played). OAR has no per-animation conditions: Base's
# dodge clips are disabled per animation in its user.json (replacementAnimDatas, both projects) and re-homed, byte for byte,
# in our own submod WAND_DODGE_FOLDER whose conditions add the talent - the staff overlay's shape (write_dodge_submod there).
BASE_DODGE_CLIPS = ('DodgeBack.hkx', 'DodgeLeft.hkx', 'DodgeRight.hkx', 'Sneakrun_forwardroll.hkx',
                    'TKDodge/DodgeBack.hkx', 'TKDodge/DodgeForward.hkx', 'TKDodge/DodgeLeft.hkx', 'TKDodge/DodgeRight.hkx',
                    'TKDodge/StepDodgeBack.hkx', 'TKDodge/StepDodgeForward.hkx', 'TKDodge/StepDodgeLeft.hkx', 'TKDodge/StepDodgeRight.hkx')
WAND_DODGE_FOLDER = 'Zenderal Wand Dodge'
WAND_DODGE_PRIORITY = WAND_PRIORITY + 199          # above Base (+0) and every attack folder, below the Dodge folders (+200)
# dTry's Key Utils' direction effects (Keytrace.esp 0x801 forward / 0x802 left / 0x803 back / 0x804 right) NEVER fire in this list
# (StanceMovesets found it first: its Keytrace folders are regated the same way), and every directional wand folder waits for
# one, so no directional power attack ever played (2026-12-29 22:07 log: only $Flipendo / $Stupefy fired). Each such condition
# becomes: moving that way (OAR IsMovementDirection 1 forward / 2 right / 3 back / 4 left) OR DMK's DirecionalCycleMoveset
# reading it (1 / 3 / 5 / 7). The TDM dodge folders pair two directions and stay as they are (dead both ways).
KEYTRACE_PLUGIN = 'Keytrace.esp'
KEYTRACE_DIRS = {'801': (1, 1), '802': (4, 7), '803': (3, 5), '804': (2, 3)}   # id: (OAR move, DMK value)


def direction_cond(move, dmk):
    return {'condition': 'OR', 'requiredVersion': '1.0.0.0', 'Conditions': [
        {'condition': 'IsMovementDirection', 'requiredVersion': '1.0.0.0', 'Direction': {'value': float(move)}},
        {'condition': 'CompareValues', 'requiredVersion': '1.0.0.0', 'Value A': {'value': float(dmk)}, 'Comparison': '==',
         'Value B': {'graphVariable': 'DirecionalCycleMoveset', 'graphVariableType': 'Int'}}]}


def regate_keytrace(conds):
    """Replace every non-negated HasMagicEffect on a Keytrace direction (recursively) by direction_cond; returns the count."""
    n = 0
    for i, c in enumerate(conds):
        if c.get('condition') == 'HasMagicEffect' and c.get('Magic effect', {}).get('pluginName') == KEYTRACE_PLUGIN and not c.get('negated'):
            fid = c['Magic effect']['formID'].upper().lstrip('0')
            assert fid in KEYTRACE_DIRS, fid
            conds[i] = direction_cond(*KEYTRACE_DIRS[fid]); n += 1
        elif 'Conditions' in c:
            n += regate_keytrace(c['Conditions'])
    return n
# OAR folder -> the tag whose price gates its clips (the folder's CompareValues on Magicka, AV 25)
FOLDER_GATE = {
    'Descendo': '$Descendo', 'Glacius': '$Glacius', 'Verdimillious': '$Verdimillious', 'Bombarda': '$Bombarda',
    'Deprimo': '$Deprimo', 'Glacius Maxima': '$Glacius_Maxima', 'Verdimillious Maxima': '$Verdimillious_Maxima',
    'Bombarda Maxima': '$Bombarda_Maxima',
    'Charge Loop': '$Diabolica_C', 'Charge Loop W': '$Deprimo', 'Charge Loop D': '$Glacius_Maxima',
    'Charge Loop S': '$Verdimillious_Maxima', 'Charge Loop A': '$Bombarda_Maxima',
    'Full Charge Loop': '$Diabolica', 'Full Charge Loop W': '$Levicorpus_Descendo', 'Full Charge Loop D': '$Gelida_Tempore',
    'Full Charge Loop S': '$Tonitrus_Canere', 'Full Charge Loop A': '$Incendio_Ardere',
}


def tools():
    with open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8') as f:
        return json.load(f)


def ref(folder, form_id):
    hits = glob.glob(os.path.join(REF, folder, f'* - {form_id}_Dovapotter.esp.yaml'))
    assert len(hits) == 1, (folder, form_id, hits)
    with open(hits[0], encoding='utf-8', newline='') as f:
        return os.path.basename(hits[0]), f.read()


def sub(text, pattern, repl, count=1, flags=re.M):
    # the Spriggit YAML is CRLF: a trailing `$` must be written `(?=\r?$)` (CLAUDE.md guardrail 10); the replacement's `\n`
    # become the file's own line ending
    assert not pattern.endswith('$') or pattern.endswith('(?=\\r?$)'), pattern
    nl = '\r\n' if '\r\n' in text else '\n'
    new, n = re.subn(pattern, repl.replace('\n', nl), text, flags=flags)
    assert n == count, (pattern, n, count)
    return new


def strip_vmad(text):
    assert text.count('VirtualMachineAdapter:') == 1, 'no VMAD to strip'
    return sub(text, r'VirtualMachineAdapter:\r?\n(?:  .*\r?\n)*', '', flags=0)


def not_boss_condition(text):
    # HasKeyword ActorTypeBoss == 0, appended to the effect's conditions (Levicorpus already carries five: not a dragon, not a
    # ghost, not restrained...; the list is AND-joined, and its block is the last thing in the record's YAML)
    nl = '\r\n' if '\r\n' in text else '\n'
    item = nl.join(['- MutagenObjectType: ConditionFloat', '  Data:', '    MutagenObjectType: HasKeywordConditionData', f'    Keyword: 090CA9:{SKY}'])
    if 'Conditions:' in text:
        assert re.search(r'^Conditions:', text, re.M) and text.rstrip('\r\n').endswith('ConditionData'), 'conditions are not the last block'
        return text.rstrip('\r\n') + nl + item + nl
    return text.rstrip('\r\n') + nl + 'Conditions:' + nl + item + nl


def write(folder, name, text):
    d = os.path.join(ESP_DIR, folder)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, name), 'w', encoding='utf-8', newline='') as f:
        f.write(text)


def build_esp():
    if os.path.isdir(ESP_DIR):
        shutil.rmtree(ESP_DIR)
    os.makedirs(ESP_DIR)
    write('', 'RecordData.yaml', '\n'.join([
        'SpriggitSource:', '  PackageName: Spriggit.Yaml.Skyrim', '  Version: 0.40', f'ModKey: {PLUGIN}', 'GameRelease: EnderalSE',
        'ModHeader:', '  Flags:', '  - Small', '  Stats:', '    Version: 1.7', '  Author: Zenderal',
        "  Description: 'Hogwarts in Skyrim wands balanced for Enderal (the Zenderal Sorcery tree). Overrides Dovapotter.esp only - the wand scripts, the slows, knockdowns, time stop and the big staggers. Generated by src/SorceryWand/tools/01-build-wand-patch.py. Load after Dovapotter.esp.'",
        '  MasterReferences:', f'  - Master: {SKY}', '    FileSize: 0', '  - Master: Update.esm', '    FileSize: 0',
        '  - Master: Enderal - Forgotten Stories.esm', '    FileSize: 0', f'  - Master: {DOVA}', '    FileSize: 0', '  INTV: 1', '']))
    write('', 'spriggit-meta.json', json.dumps({'PackageName': 'Spriggit.Yaml.Skyrim', 'Version': '0.40.0', 'Release': 'EnderalSE', 'ModKey': PLUGIN}, indent=2) + '\n')
    n = 0
    wands = []
    # 1. the eight wands: no script, 5 damage, no gold value
    for fid in ('000894', '00089C', '00089D', '00089E', '00089F', '0008A0', '0008A1', '0008A2'):
        name, t = ref('Weapons', fid)
        t = strip_vmad(t)
        t = sub(t, r'^  Damage: 10(?=\r?$)', f'  Damage: {WAND_DAMAGE}')
        t = sub(t, r'^  Value: 290(?=\r?$)', '  Value: 0')   # worthless: a respec hands the wand back, so refund-and-sell must earn nothing (curator 2027-01-01)
        t = sub(t, r'^EquipmentType: 013F45:Skyrim\.esm(?=\r?$)', 'EquipmentType: 013F42:Skyrim.esm')   # BothHands -> RightHand: a spell in the left hand (curator 22:40)
        assert f'- {WAND_KEYWORD}:{DOVA}' in t
        write('Weapons', name, t); n += 1
        wands.append((re.search(r'^EditorID: (\S+)', t, re.M).group(1).lstrip('0_'), fid))
    # 1b. reforging (curator 2027-01-01: "allow user to reforge their wand and Bladestaff to the other models at a blacksmith
    # forge"): a forge recipe (CraftingSmithingForge 088105) for every ordered pair of the eight: eats one wand, gives the other,
    # shown only while the eaten one is carried. Free: the wands are worth 0 gold and only a Sorcerer's Wand owner has one.
    r = 0
    for sname, src in wands:
        for dname, dst in wands:
            if src == dst:
                continue
            fid = f'{REFORGE_FIRST_ID + r:06X}'
            write('ConstructibleObjects', f'ZSW_Reforge_{sname}_To_{dname} - {fid}_{PLUGIN}.yaml', '\n'.join([
                f'FormKey: {fid}:{PLUGIN}', f'EditorID: ZSW_Reforge_{sname}_To_{dname}', 'Version2: 1', 'Items:', '- Item:', f'    Item: {src}:{DOVA}', '    Count: 1',
                'Conditions:', '- MutagenObjectType: ConditionFloat', '  CompareOperator: GreaterThanOrEqualTo', '  Data:',
                '    MutagenObjectType: GetItemCountConditionData', f'    ItemOrList: {src}:{DOVA}', '  ComparisonValue: 1',
                f'CreatedObject: {dst}:{DOVA}', f'WorkbenchKeyword: 088105:{SKY}', 'CreatedObjectCount: 1', '']))
            r += 1; n += 1
    assert r == 56, r
    # 2. the slows
    name, t = ref('Spells', '00080A')   # Glacius
    t = sub(t, rf'- BaseEffect: 00080D:{re.escape(DOVA)}\r?\n  Data:\r?\n    Duration: 3', f'- BaseEffect: {SLOW_EFFECT}:{PLUGIN}\n  Data:\n    Magnitude: {SLOW[0]}\n    Duration: {SLOW[1]}', flags=0)
    write('Spells', name, t); n += 1
    name, t = ref('Spells', '000811')   # Glacius Maxima
    t = sub(t, rf'- BaseEffect: 000812:{re.escape(DOVA)}\r?\n  Data:\r?\n    Area: 20\r?\n    Duration: 3', f'- BaseEffect: {SLOW_EFFECT}:{PLUGIN}\n  Data:\n    Magnitude: {SLOW[0]}\n    Area: 20\n    Duration: {SLOW[1]}', flags=0)
    write('Spells', name, t); n += 1
    write('MagicEffects', f'ZP_Wand_Slow - {SLOW_EFFECT}_{PLUGIN}.yaml', '\n'.join(
        [f'FormKey: {SLOW_EFFECT}:{PLUGIN}', 'EditorID: ZP_Wand_Slow', 'VirtualMachineAdapter:', '  Scripts:', '  - Name: ZP_WandSlowEffect', '    Properties: []',
         'Name:', '  TargetLanguage: English', '  Value: Glacius', 'Flags:', '- Hostile', '- Detrimental', '- Recover',
         'Archetype:', '  MutagenObjectType: MagicEffectArchetype', '  Type: Script', 'CastType: FireAndForget', 'TargetType: Aimed',
         'DualCastScale: 1', 'CastingSoundLevel: Silent', 'Sounds: []', 'Description:', '  TargetLanguage: English', '  Value: Slowed by <mag>% for <dur> seconds.', ''])); n += 1
    # 2b. the light swing's Magicka return: BasicMGFX (Flipendo only) runs StupefyScript = base Magicka / 20 per hit (5%);
    # ZP_WandBasicRegen with Divisor 33.333 = 3% (curator 22:45: "reduce the mana gained from the basic wand attack by 40%")
    name, t = ref('MagicEffects', '000858')   # BasicMGFX
    t = sub(t, r'^  - Name: StupefyScript(?=\r?$)', '  - Name: ZP_WandBasicRegen\n    Properties:\n    - MutagenObjectType: ScriptFloatProperty\n      Name: Divisor\n      Data: 33.333')
    write('MagicEffects', name, t); n += 1
    # 3. knockdowns: Descendo = a full stagger, never on a boss; Deprimo = damage + a full stagger push
    name, t = ref('MagicEffects', '00083F')   # DescendoFF
    t = not_boss_condition(strip_vmad(t))
    write('MagicEffects', name, t); n += 1
    name, t = ref('Spells', '00083E')   # Descendo
    t = sub(t, rf'- BaseEffect: 00083F:{re.escape(DOVA)}\r?\n  Data: \{{\}}', f'- BaseEffect: 00083F:{DOVA}\n  Data:\n    Magnitude: 1', flags=0)
    write('Spells', name, t); n += 1
    name, t = ref('MagicEffects', '000840')   # DeprimoFF
    write('MagicEffects', name, strip_vmad(t)); n += 1
    name, t = ref('Spells', '000841')   # Deprimo
    t = sub(t, rf'(- BaseEffect: 000840:{re.escape(DOVA)}\r?\n  Data:\r?\n    Magnitude: 55\r?\n    Area: 8\r?\n)', rf'\1- BaseEffect: 0008B5:{DOVA}\n  Data:\n    Magnitude: 1\n    Area: 8\n', flags=0)
    t = sub(t, r'    Magnitude: 55', '    Magnitude: 45')
    write('Spells', name, t); n += 1
    name, t = ref('MagicEffects', '000842')   # LevicorpusDescendoFF: his script stays, bosses are left out
    write('MagicEffects', name, not_boss_condition(t)); n += 1
    # 4. the time stop, the staggers, Protego, the full-charge damage
    name, t = ref('Spells', '000824')
    t = sub(t, r'    Magnitude: 0\.01\r?\n    Duration: 10', f'    Magnitude: {TIME_STOP[0]}\n    Duration: {TIME_STOP[1]}', flags=0)
    # 00:10: the freeze chance rides Gelida Tempore's area (same Area as GelidaTemporeFF); its spell + effect are ours
    t = sub(t, rf'(- BaseEffect: 000827:{re.escape(DOVA)}\r?\n  Data:\r?\n    Area: 30)', rf'\1\n- BaseEffect: {FREEZE_CHANCE_EFFECT}:{PLUGIN}\n  Data:\n    Area: 30', flags=0)
    write('Spells', name, t); n += 1
    write('MagicEffects', f'ZP_Wand_FreezeChance - {FREEZE_CHANCE_EFFECT}_{PLUGIN}.yaml', '\n'.join(
        [f'FormKey: {FREEZE_CHANCE_EFFECT}:{PLUGIN}', 'EditorID: ZP_Wand_FreezeChance', 'VirtualMachineAdapter:', '  Scripts:', '  - Name: ZP_WandFreezeChance', '    Properties:',
         '    - MutagenObjectType: ScriptObjectProperty', '      Name: FreezeSpell', f'      Object: {FREEZE_SPELL}:{PLUGIN}',
         '    - MutagenObjectType: ScriptObjectProperty', '      Name: BossKeyword', f'      Object: {BOSS_KEYWORD}:{SKY}',
         '    - MutagenObjectType: ScriptIntProperty', '      Name: Chance', f'      Data: {FREEZE_CHANCE}',
         'Name:', '  TargetLanguage: English', '  Value: Gelida Tempore', 'Flags:', '- Detrimental', '- NoMagnitude', '- HideInUI', '- Painless',
         'MagicSkill: Destruction', 'SpellmakingArea: 30', 'Archetype:', '  MutagenObjectType: MagicEffectArchetype', '  Type: Script', 'CastType: FireAndForget',
         'DualCastScale: 1', 'CastingSoundLevel: Silent', 'Sounds: []', 'Description:', '  TargetLanguage: English', "  Value: ''", ''])); n += 1
    name, t = ref('MagicEffects', '00080D')   # GlaciusFF2, Smooth's paralysis: copied verbatim onto our FormKey, Aimed -> TargetActor (cast by script, no projectile)
    t = sub(t, rf'^FormKey: 00080D:{re.escape(DOVA)}(?=\r?$)', f'FormKey: {FREEZE_EFFECT}:{PLUGIN}')
    t = sub(t, r'^EditorID: GlaciusFF2(?=\r?$)', 'EditorID: ZP_Wand_Freeze')
    t = sub(t, r'^TargetType: Aimed(?=\r?$)', 'TargetType: TargetActor')
    write('MagicEffects', f'ZP_Wand_Freeze - {FREEZE_EFFECT}_{PLUGIN}.yaml', t); n += 1
    write('Spells', f'ZP_Wand_FreezeSpell - {FREEZE_SPELL}_{PLUGIN}.yaml', '\n'.join(
        [f'FormKey: {FREEZE_SPELL}:{PLUGIN}', 'EditorID: ZP_Wand_FreezeSpell', 'Name:', '  TargetLanguage: English', '  Value: Gelida Tempore', 'Description:', '  TargetLanguage: English', "  Value: ''",
         'Flags:', '- NoAbsorbOrReflect', 'CastType: FireAndForget', 'TargetType: TargetActor', 'Effects:', f'- BaseEffect: {FREEZE_EFFECT}:{PLUGIN}', '  Data:', f'    Duration: {FREEZE_SECONDS}', ''])); n += 1
    name, t = ref('Spells', '0008CF')
    write('Spells', name, sub(t, r'    Magnitude: 50(?=\r?$)', f'    Magnitude: {SPRINT_STAGGER}')); n += 1
    name, t = ref('Spells', '0008B8')
    write('Spells', name, sub(t, r'    Magnitude: 1(?=\r?$)', f'    Magnitude: {CHARGE_STAGGER}')); n += 1
    name, t = ref('Spells', '000849')
    write('Spells', name, sub(t, r'    Duration: 12(?=\r?$)', f'    Duration: {REFLECT_SECONDS}')); n += 1
    for fid in ('000850', '000851'):
        name, t = ref('Spells', fid)
        write('Spells', name, sub(t, r'    Magnitude: 125(?=\r?$)', f'    Magnitude: {FULL_CHARGE_DAMAGE}')); n += 1
    name, t = ref('Spells', '000845')
    write('Spells', name, sub(t, r'    Magnitude: 50(?=\r?$)', f'    Magnitude: {LEVICORPUS_DAMAGE}')); n += 1
    name, t = ref('Spells', '0008AE')
    write('Spells', name, sub(t, r'    Magnitude: 60(?=\r?$)', f'    Magnitude: {DIABOLICA_HAZARD_DAMAGE}')); n += 1
    # 5. Protego's ward wears the list's bubble (curator 22:58: "the ward doesn't have a visual ... add the Ward bubble we use")
    write('ArtObjects', f'ZP_Wand_WardBubble - {WARD_ART}_{PLUGIN}.yaml', '\n'.join(
        [f'FormKey: {WARD_ART}:{PLUGIN}', 'EditorID: ZP_Wand_WardBubble', 'Model:', '  File: magic\\00SPRestorationShieldFX.nif',
         '  Data: 0x020000000000000000000000', 'Type:', '- MagicCasting', ''])); n += 1
    name, t = ref('MagicEffects', '000848')   # Reflect: ReflectCast art -> the bubble, Levin's ward sounds
    t = sub(t, rf'^HitEffectArt: 00088F:{re.escape(DOVA)}(?=\r?$)', f'HitEffectArt: {WARD_ART}:{PLUGIN}')
    # 00:25 (curator: "the full charged release AOE gets cancelled 80% of the time"): Smooth's ReflectMech answers every absorbed
    # hostile spell with a bashStart animation (its Hitback state) - the player's OWN DiabolicaStaggerArea (Hostile, Area 80,
    # centred on the warded player) included, so with the ward up from the charge start the stagger burst bashed the release
    # away (Papyrus log: ReflectMech's UnregisterForAnimationEvent errors right after every $Diabolica_C). ZP_WandWard keeps
    # the reflect (the spell cast back at its caster + ReflectFX), ignores the player's own spells, never animates, and runs
    # its full duration (no Attackstop / Blockstop dispel). ReflectCastFX was an unset, dead property.
    t = sub(t, r'  - Name: ReflectMech\r?\n    Properties:\r?\n    - MutagenObjectType: ScriptObjectProperty\r?\n      Name: ReflectCastFX\r?\n', '  - Name: ZP_WandWard\n    Properties:\n', flags=0)
    t = sub(t, r'^Sounds: \[\](?=\r?$)', 'Sounds:\n' + '\n'.join(WARD_SOUNDS))
    write('MagicEffects', name, t); n += 1
    # 6. the full-charge tells
    for aid, (elem, edid) in CLOAK_ARTS.items():
        write('ArtObjects', f'ZP_Wand_{edid}Art - {aid}_{PLUGIN}.yaml', '\n'.join(
            [f'FormKey: {aid}:{PLUGIN}', f'EditorID: ZP_Wand_{edid}Art', 'FormVersion: 44', 'ObjectBounds:', '  First: -8, -8, -8', '  Second: 8, 8, 8',
             'Model:', f'  File: meshes\\zenderal\\prophecy\\bladestaff\\cloak{elem}.nif', 'Type:', '- MagicHitEffect', ''])); n += 1
    for fid, (art, efsh, sndr) in CHARGE_TELLS.items():
        name, t = ref('MagicEffects', fid)
        if art:
            t = sub(t, rf'^HitEffectArt: 0008[BC][EF0-1]:{re.escape(DOVA)}(?=\r?$)', f'HitEffectArt: {art}:{PLUGIN}')
        else:
            t = sub(t, r'^CastType: FireAndForget(?=\r?$)', f'CastType: FireAndForget\nHitShader: {efsh}:{SKY}')
        t = sub(t, r'^Sounds: \[\](?=\r?$)', f'Sounds:\n- Type: OnHit\n  Sound: {sndr}:{SKY}')
        write('MagicEffects', name, t); n += 1
    # 2026-12-30: the first-person combo step (ZenICSheatheFix [FirstPersonCombo] writes it, the first-person OAR submods of
    # 02-build-first-person.py compare it): 1 -> 2 -> 3 -> 4 -> 5 -> 2, back to 1 when no attack follows within the window
    write('Globals', f'ZSW_FirstPersonComboStep - {COMBO_GLOBAL}_{PLUGIN}.yaml', '\n'.join([
        'MutagenObjectType: GlobalShort', f'FormKey: {COMBO_GLOBAL}:{PLUGIN}', 'EditorID: ZSW_FirstPersonComboStep', 'Data: 1', ''])); n += 1
    print(f'{n} records -> {ESP_DIR}')


def build_overlay(t):
    src_mod = os.path.join(t['modsDir'], SOURCE_MOD)
    assert os.path.isdir(src_mod), src_mod
    oar_src = os.path.join(src_mod, 'meshes', 'Actors', 'Character', 'animations', 'OpenAnimationReplacer', 'Hogwarts in Skyrim')
    assert os.path.isdir(oar_src), oar_src
    for sub_dir in ('meshes', 'SKSE'):
        p = os.path.join(DIST, sub_dir)
        if os.path.isdir(p):
            shutil.rmtree(p)
    written = 0
    gated = set()
    dodge_gated = []
    regated = 0
    base_disabled, base_conds = None, None
    for cfg_path in sorted(glob.glob(os.path.join(oar_src, '*', 'config.json'))):
        folder = os.path.basename(os.path.dirname(cfg_path))
        with open(cfg_path, encoding='utf-8-sig') as f:
            cfg = json.load(f)
        assert not os.path.exists(os.path.join(os.path.dirname(cfg_path), 'user.json')), f'{folder} already has a user.json'
        conds = cfg.get('conditions', [])
        if folder in FOLDER_GATE:
            price = CASTS[FOLDER_GATE[folder]][2]
            hits = [c for c in conds if c.get('condition') == 'CompareValues' and c.get('Value A', {}).get('actorValue') == 25]
            assert len(hits) == 1, (folder, len(hits))
            hits[0]['Value B'] = {'value': float(price)}
            gated.add(folder)
        if not folder.startswith('Dodge'):
            regated += regate_keytrace(conds)
        if folder == 'Base':
            for rel in BASE_DODGE_CLIPS:
                assert os.path.isfile(os.path.join(os.path.dirname(cfg_path), *rel.split('/'))), rel
            # the path as OAR keys it is not documented: both the on-disk casing (Hogwarts ships `Actors\Character`) and all-lowercase
            # (the engine's hkx keys) are listed; an entry that matches nothing is ignored
            disk_rel = os.path.relpath(os.path.dirname(cfg_path), t['modsDir'] + os.sep + SOURCE_MOD).replace('/', '\\')
            paths = []
            for rel in BASE_DODGE_CLIPS:
                p1 = 'data\\' + disk_rel + '\\' + rel.replace('/', '\\')
                paths += [p1] + ([p1.lower()] if p1.lower() != p1 else [])
            base_disabled = [{'projectName': proj, 'path': p, 'disabled': True} for proj in ('DefaultMale', 'DefaultFemale') for p in paths]
        if folder.startswith('Dodge'):
            conds.append({'condition': 'HasPerk', 'requiredVersion': '1.0.0.0',
                          'Perk': {'pluginName': PROPHECY, 'formID': TALENTS[DODGE_PERK][0].lstrip('0')}})
            dodge_gated.append(folder)
        pr = cfg['priority']
        assert pr >= WAND_PRIORITY_BASE, (folder, pr)
        user = {'name': folder, 'description': f'{MOD_NAME} overlay (01-build-wand-patch.py): priority lifted above the sword movesets, Magicka gate = our price',
                'priority': WAND_PRIORITY + (pr - WAND_PRIORITY_BASE), 'disabled': False, 'conditions': conds}
        if folder == 'Base':
            user['replacementAnimDatas'] = base_disabled
            base_conds = [c for c in conds]
        out = os.path.join(DIST, *OAR_REL.split('/'), folder, 'user.json')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'w', encoding='utf-8') as f:
            json.dump(user, f, indent=1)
        written += 1
    assert gated == set(FOLDER_GATE), set(FOLDER_GATE) - gated
    assert len(dodge_gated) == 10, dodge_gated
    assert regated == 8, regated   # the 4 directional power attacks + their 4 charges
    assert base_disabled and len(base_disabled) == 4 * len(BASE_DODGE_CLIPS), 'Base folder not seen'
    # the wand's dodge, re-homed with the talent
    dst = os.path.join(DIST, *OAR_REL.split('/'), WAND_DODGE_FOLDER)
    copied = 0
    for rel in BASE_DODGE_CLIPS:
        f = os.path.join(oar_src, 'Base', *rel.split('/')); o = os.path.join(dst, *rel.split('/'))
        os.makedirs(os.path.dirname(o), exist_ok=True); shutil.copyfile(f, o)
        assert open(f, 'rb').read() == open(o, 'rb').read(); copied += 1
    cfg = {'name': WAND_DODGE_FOLDER, 'description': f'{MOD_NAME} overlay (01-build-wand-patch.py): Hogwarts in Skyrim\'s Base dodge clips, byte for byte, with the Misty Step talent',
           'priority': WAND_DODGE_PRIORITY, 'overrideAnimationsFolder': '',
           'conditions': base_conds + [{'condition': 'HasPerk', 'requiredVersion': '1.0.0.0', 'Perk': {'pluginName': PROPHECY, 'formID': TALENTS[DODGE_PERK][0].lstrip('0')}}]}
    with open(os.path.join(dst, 'config.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(cfg, fh, indent=1)
    print(f'  {WAND_DODGE_FOLDER}: {copied} Base dodge clips re-homed with Misty Step (priority {WAND_DODGE_PRIORITY})')
    # the shadow ini: the mod's file with every priced cast removed (they are the DLL's now)
    with open(os.path.join(src_mod, *INI_REL.split('/')), encoding='utf-8-sig') as f:
        lines = f.read().splitlines()
    kept, dropped = [], []
    for line in lines:
        m = re.match(r'\s*(\$\w+)\s*=', line)
        if m and m.group(1) in CASTS:
            dropped.append(m.group(1))
            continue
        kept.append(line)
    assert set(dropped) == set(CASTS), set(CASTS) ^ set(dropped)
    header = [f'; {MOD_NAME}: SAME NAME as Hogwarts in Skyrim\'s own ini, so MO2 shadows it (Payload Interpreter reads every ini here).',
              '; Generated by src/SorceryWand/tools/01-build-wand-patch.py. Only the free charge-state / FX casts stay with Payload',
              '; Interpreter; every priced cast is in SKSE/Plugins/ZenProphecyRage.wand.json (ZenProphecyRage.dll 1.47.0, Mana', '; requirement = cost, Elementalism scaling).', '']
    out = os.path.join(DIST, *INI_REL.split('/'))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        f.write('\n'.join(header + kept) + '\n')
    # the DLL's table
    assert set(TAG_TALENT) == set(CASTS), set(TAG_TALENT) ^ set(CASTS)
    casts = {tag: {'plugin': DOVA, 'id': fid, 'mana': mana, 'self': self_,
                   'perk': {'plugin': PROPHECY, 'id': TALENTS[TAG_TALENT[tag]][0], 'name': TALENTS[TAG_TALENT[tag]][1]}}
             for tag, (fid, self_, mana) in CASTS.items()}
    # 23:30 (curator: "the Ward doesn't appear when using the standard power attack ... I want the bubble to appear"; 00:05:
    # "when holding the power attack with no directional movement"; 00:10: "at the beginning of the power attack charge", not
    # the release): no clip of Smooth's carries $Reflect (his passive cast it on blocks, which the WEAPs lost). A held power
    # attack fires $Charge_E, then its direction tag ($Charge_D/G/B/V - none when standing), then $Charge_1 (the charge start,
    # every direction), then the full-charge tell and the release. So the bubble chains off $Charge_1 (ZenProphecyRage.dll
    # 1.48.0 `also`, its own talent + Mana gate) and $Reflect is skipped when a direction tag fired within the last second
    # (1.50.0 `unlessRecent`) - the standing charge alone raises the ward, at its start.
    casts['$Charge_1']['also'] = ['$Reflect']
    casts['$Reflect']['unlessRecent'] = {'tags': ['$Charge_D', '$Charge_G', '$Charge_B', '$Charge_V'], 'seconds': 1.0}
    dll = {'$comment': f'{MOD_NAME}: ZenProphecyRage.dll 1.49.0 casts these on the wand clips\' PIE payloads when the right-hand weapon carries the wand keyword. Generated by src/SorceryWand/tools/01-build-wand-patch.py.',
           'keyword': {'plugin': DOVA, 'id': WAND_KEYWORD}, 'casts': casts,
           'scale': {'skill': 'Elementalism (Destruction)', 'steps': [list(st) for st in WAND_SCALE_STEPS]},
           'scaled': [{'plugin': DOVA, 'id': fid, 'name': nm} for fid, nm in SCALED_EXTRA.items()]}
    out = os.path.join(DIST, *DLL_JSON_REL.split('/'))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(dll, f, indent=1)
    print(f'{written} user.json ({len(gated)} with a Magicka gate, {len(dodge_gated)} dodge folders on Misty Step, {regated} Keytrace directions regated) + {INI_REL} ({len(kept)} lines kept, {len(dropped)} casts moved) + {DLL_JSON_REL} -> {DIST}')


def deploy(t):
    dest = os.path.join(t['modsDir'], MOD_NAME)
    os.makedirs(dest, exist_ok=True)
    copied, locked = 0, []
    for dirpath, _, files in os.walk(DIST):
        for fn in files:
            src = os.path.join(dirpath, fn)
            rel = os.path.relpath(src, DIST)
            out = os.path.join(dest, rel)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            try:
                shutil.copy2(src, out)
            except PermissionError:                     # the game holds it: redeploy with the game closed
                locked.append(rel); continue
            copied += 1
    meta = os.path.join(dest, 'meta.ini')
    if not os.path.exists(meta):
        with open(meta, 'w', encoding='utf-8') as f:
            f.write('[General]\nmodid=0\nversion=1.0.0\nnewestVersion=\ncategory=0\ninstallationFile=\ncomments=Generated by src/SorceryWand/tools/01-build-wand-patch.py; nothing here is hand-edited. Sort ABOVE Hogwarts in Skyrim.\n')
    print(f'{copied} files -> {dest}')
    if locked:
        print(f'LOCKED (in use, NOT deployed - rerun --deploy with the game closed): {locked}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--deploy', action='store_true')
    ap.add_argument('--overlay-only', action='store_true')
    a = ap.parse_args()
    t = tools()
    if not a.overlay_only:
        build_esp()
    build_overlay(t)
    if a.deploy:
        deploy(t)


if __name__ == '__main__':
    main()
