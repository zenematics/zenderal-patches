r"""Concoctions: six oils to throw (curator, 2026-12-27):

  Fire Oil       "Damage overtime Burn"
  Ice Oil        "Chilled Slow, Weaker enemies can freeze"
  Shock Oil      "Static shock damage over time, short term stun on weaker targets"
  Poison Oil     "Poison Damage overtime, ramps up"
  Corrosive Oil  "Strips armor"
  Silver Oil     "Debuffs Undead to take full damage from non-silver / magical weapons for a short time"

"just include Concoctions as an existing perks additional benefit, which unlocks the ability to craft and use all of them.
they need a basic recipe and need to be made at the alchemy bench, they can be used via a Throw Concoction power": the
host is Experimenter 069D16 (it already unlocks a recipe, Ambrosia). The perk adds a choice to every alchemy bench, the
way SureAI's _00E_SE_DismantlePerk adds one to the smelter: a crafting furniture of our own in the ability cell, activated
from afar, whose keyword lists the six recipes (the alchemy menu itself cannot show recipes). ZEN_PO_ConcoctionsSC gives the
power and throws the vials with Prophecy's gadget throw (ZP_GadgetThrow, Enderal's Starling Dummy chain: spell -> effect ->
projectile -> explosion -> placed burst activator, ZEN_PO_OilBurstSC). The numbers, the recipes and the host are Claude's.

The first build (same day) hung six memory stars in the meditation; the curator saw them float. Their IDs are RETIRED.

Meshes: tools/05. Run order 01 -> 02 -> 03 -> 04 -> 06.   python -I src/PerkOverhaul/tools/06-build-concoctions.py
"""
import glob
import os
import re
import shutil

BASE = 'reference/base-2.1.4.4/Skyrim'
CELL = 'Cells/2/2/abilitycontainer - 01A01A_Skyrim.esm'          # no plugin of the list edits it after FS
FS_BASE = 'reference/base-2.1.4.4/EnderalFS'
OUT = 'src/PerkOverhaul/PerkOverhaulESP'
MOD = 'Zenderal - Perk Overhaul.esp'
S = ':Skyrim.esm'
EGO = ':Enderal SE - Gameplay Overhaul.esp'
PLAYER = '000014' + S
MESHES = 'Zenderal\\PerkOverhaul\\'
RADIUS = 250.0
FEET = round(RADIUS / 21.3)
YIELD = 3                       # vials a recipe

FIRE_S, SHOCK_S, ICE_S, FREEZE_S, STUN_S, STRIP_S, SILVER_S = 8, 6, 8, 4, 2, 20, 20
SLOW = 40
RAMP_STEP = 3                   # ZEN_PO_OilRampSC.Interval; four layers of 12 / 9 / 6 / 3 seconds
DMG = {'Fire': (5, 0.2), 'Shock': (4, 0.2), 'Poison': (1, 0.1)}     # a second: base, per point of Alchemy

EXPERIMENTER = '069D16' + S
LUBE_OIL = '0F11C0' + S          # every recipe's base; alchemists sell it
# order = FormID order, never change it
OILS = {
    'Fire':      {'add': ('0BFB09', 'Coal'), 'light': 'FF8A2A', 'model': 'Magic\\FireBallExp01.nif', 'sound': '02518E' + S, 'impact': '026113' + S},
    'Ice':       {'add': ('03AD5F', 'Frost Salts'), 'light': '98CBFF', 'model': 'Magic\\ExplosionFrost01.nif', 'sound': '03EDD8' + S, 'impact': '018A2E' + S},
    'Shock':     {'add': ('04DA73', 'Firefly'), 'light': 'A088FF', 'model': 'Magic\\ExplosionShock01.nif', 'sound': '03F206' + S, 'impact': '059ED9' + S},
    'Poison':    {'add': ('09151B', 'Spider Egg'), 'light': '55E850', 'model': MESHES + 'Burst_Poison.nif', 'sound': '06CB4D' + S, 'impact': None},
    'Corrosive': {'add': ('034CDF', 'Salt'), 'light': 'DDF028', 'model': MESHES + 'Burst_Corrosive.nif', 'sound': '06CB4D' + S, 'impact': None},
    'Silver':    {'add': ('05ACDF', 'Silver Ore'), 'light': 'F0F4FF', 'model': 'Magic\\TurnUndeadMassExplosion.nif', 'sound': '0960EA' + S, 'impact': None},
}


def per(name):
    b, k = DMG[name]
    n = round(1 / k)
    assert abs(n * k - 1) < 1e-9
    return f'{b} damage a second, plus 1 for every {n} points of your Alchemy'


TEXT = {   # what the vial does; "%" is doubled for the message box
    'Fire': f'It bursts into flames. Every enemy within {FEET} feet burns for {FIRE_S} seconds, taking {per("Fire")}.',
    'Ice': f'Every enemy within {FEET} feet is chilled and moves {SLOW}% slower for {ICE_S} seconds. Weaker enemies, those no higher than your level and never bosses or unique enemies, freeze solid for {FREEZE_S} seconds first.',
    'Shock': f'Every enemy within {FEET} feet is charged with static for {SHOCK_S} seconds, taking {per("Shock")}. Weaker enemies, those no higher than your level and never bosses or unique enemies, are also stunned for {STUN_S} seconds.',
    'Poison': f'Every enemy within {FEET} feet is poisoned for {RAMP_STEP * 4} seconds. The poison starts at {per("Poison")}, and grows every {RAMP_STEP} seconds until it is four times as strong.',
    'Corrosive': f'The acid eats away all the armor of every enemy within {FEET} feet for {STRIP_S} seconds.',
    'Silver': f'It coats every undead and ghost within {FEET} feet for {SILVER_S} seconds. Your weapons wound them as if they were made of silver, and they lose their resistance to magic.',
}

KEYS = ('perk', 'msg', 'power', 'gate', 'throwsp', 'throwme', 'proj', 'exp', 'burst', 'stat', 'light', 'spell', 'me',
        'star', 'starref', 'point', 'line')
RETIRED = {'perk', 'msg', 'power', 'gate', 'star', 'starref', 'point', 'line', 'quest'}     # the memory stars': never reuse
EXTRA = ('quest', 'freezesp', 'freezeme', 'stunsp', 'stunme', 'layer1', 'layer2', 'layer3', 'layerme')
SECOND = ('mainquest', 'throw', 'throwgate', 'picker', 'benchkw', 'bench', 'benchref')         # from 0x88B, then the items
FIRST = 0x81C
IDS = {}
for _i, _o in enumerate(OILS):
    for _j, _k in enumerate(KEYS):
        IDS[_o, _k] = FIRST + _i * len(KEYS) + _j
for _j, _k in enumerate(EXTRA):                 # append only
    IDS['', _k] = FIRST + len(OILS) * len(KEYS) + _j
for _k in SECOND + tuple(f'{_n}{_o}' for _o in OILS for _n in ('vial', 'recipe')):      # append only
    IDS['', _k] = max(IDS.values()) + 1
assert IDS['', 'mainquest'] == 0x88B and max(IDS.values()) <= 0x8FF


def fk(oil, key):
    assert key not in RETIRED, key
    return f'{IDS[oil, key]:06X}:{MOD}'


def read(path):
    return open(path, encoding='utf-8', newline='').read().replace('\r\n', '\n')


def write(folder, text):
    f = re.search(r'^FormKey: (\w{6}):(.+)$', text, re.M)
    e = re.search(r'^EditorID: (.+)$', text, re.M)
    path = os.path.join(OUT, folder, f'{e[1]} - {f[1]}_{f[2]}.yaml')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='').write(text.replace('\n', '\r\n'))


def one(kind, fid):
    hits = glob.glob(f'{BASE}/{kind}/* - {fid}_Skyrim.esm.yaml')
    assert len(hits) == 1, (kind, fid, hits)
    return read(hits[0])


def sub1(text, pat, rep):
    out, n = re.subn(pat, lambda m: rep, text, count=1, flags=re.M)
    assert n == 1, pat
    return out


def loc(field, value, ind=''):
    if '\r\n' in value:                   # line breaks need YAML's double quotes
        q = value.replace(chr(92), chr(92) * 2).replace('"', chr(92) + '"').replace('\r\n', chr(92) + 'r' + chr(92) + 'n')
        return f'{ind}{field}:\n{ind}  TargetLanguage: English\n{ind}  Value: "{q}"\n'
    return f"{ind}{field}:\n{ind}  TargetLanguage: English\n{ind}  Value: '{value.replace(chr(39), chr(39) * 2)}'\n"


def english(text, name):
    text = sub1(text, r'^Name:\n(?:  .*\n)*', loc('Name', name))
    if re.search(r'^Description:', text, re.M):
        text = sub1(text, r'^Description:\n(?:  .*\n?)*', loc('Description', ''))
    return text


def prop(kind, name, value, ind='    '):
    key = 'Object' if kind == 'Object' else 'Data'
    return f'{ind}- MutagenObjectType: Script{kind}Property\n{ind}  Name: {name}\n{ind}  {key}: {value}\n'


def objs(name, values, ind='    '):
    return (f'{ind}- MutagenObjectType: ScriptObjectListProperty\n{ind}  Name: {name}\n{ind}  Objects:\n'
            + ''.join(f"{ind}  - Name: ''\n{ind}    Object: {v}\n" for v in values))


def vmad(script, props):
    return f'VirtualMachineAdapter:\n  Scripts:\n  - Name: {script}\n' + (f'    Properties:\n{props}' if props else '')


def cond(data, param='', value=None, op=None, flag=False, ind='  '):
    t = f'{ind}- MutagenObjectType: ConditionFloat\n'
    if op:
        t += f'{ind}  CompareOperator: {op}\n'
    if flag:
        t += f'{ind}  Flags:\n{ind}  - OR\n'
    t += f'{ind}  Data:\n{ind}    MutagenObjectType: {data}ConditionData\n'
    if param:
        t += f'{ind}    {param}\n'
    return t + (f'{ind}  ComparisonValue: {value}\n' if value is not None else '')


def spell(fid, edid, name, effects):
    return (f'FormKey: {fid}\nEditorID: {edid}\n' + loc('Name', name)
            + 'MenuDisplayObject: 0435A5:Skyrim.esm\nEquipmentType: 013F44:Skyrim.esm\n' + loc('Description', '')
            + 'Flags:\n- NoAbsorbOrReflect\nCastType: FireAndForget\nTargetType: TargetActor\nEffects:\n'
            + ''.join(f'- BaseEffect: {me}\n  Data:\n' + (f'    Magnitude: {m:g}\n' if m else '') + f'    Duration: {d}\n'
                      for me, m, d in effects))


def effect(fid, edid, name, archetype, *, flags=(), keywords=(), resist=None, shader=None, script='', conditions=''):
    return (f'FormKey: {fid}\nEditorID: {edid}\n{script}' + loc('Name', name) + 'MenuDisplayObject: 0435A5:Skyrim.esm\n'
            + ('Keywords:\n' + ''.join(f'- {k}\n' for k in keywords) if keywords else '')
            + 'Flags:\n' + ''.join(f'- {f}\n' for f in ('Hostile',) + tuple(flags) + ('NoArea',))
            + 'BaseCost: 1\n' + (f'ResistValue: {resist}\n' if resist else '') + (f'HitShader: {shader}\n' if shader else '')
            + f'Archetype:\n{archetype}CastType: FireAndForget\nTargetType: TargetActor\nDualCastScale: 1\n'
            'CastingSoundLevel: Silent\nSounds: []\n' + loc('Description', '')
            + ('Conditions:\n' + conditions if conditions else ''))


ARCH = '  MutagenObjectType: MagicEffectArchetype\n'
HEALTH = ARCH + '  ActorValue: Health\n'
SCRIPT = ARCH + '  Type: Script\n'
DOT = ('Detrimental', 'FXPersist', 'Painless')
# 001F93 XionWeaponEnch: keeps EGO's school damage perk (x1.2) off, so the texts' numbers are the real ones
NOSCHOOL = '001F93' + EGO


def oil_effect(oil):
    f, n = fk(oil, 'me'), f'{oil} Oil'
    e = f'ZEN_PO_Oil{oil}ME'
    if oil == 'Fire':
        return effect(f, e, n, HEALTH, flags=DOT, keywords=('01CEAD' + S, NOSCHOOL), resist='ResistFire', shader='01B212' + S)
    if oil == 'Shock':
        return effect(f, e, n, HEALTH, flags=DOT, keywords=('01CEAF' + S, NOSCHOOL), resist='ResistShock', shader='057C67' + S)
    if oil == 'Poison':
        return effect(f, e, n, HEALTH, flags=DOT, keywords=POISON_KW, resist='PoisonResist', shader='10CC64' + S,
                      script=vmad('ZEN_PO_OilRampSC', objs('Layers', [fk('', f'layer{i}') for i in (1, 2, 3)])
                                  + prop('Float', 'Interval', RAMP_STEP)))
    if oil == 'Ice':
        return effect(f, e, n, '  MutagenObjectType: MagicEffectPeakValueModArchetype\n  ActorValue: SpeedMult\n',
                      flags=('Recover', 'Detrimental', 'FXPersist'), keywords=('0B729E' + S, '01CEAE' + S), resist='ResistFrost',
                      shader='01F03A' + S)
    if oil == 'Corrosive':
        return effect(f, e, n, SCRIPT, flags=('Detrimental', 'NoMagnitude', 'FXPersist'), shader='06983B' + S,
                      script=vmad('ZEN_PO_OilStripSC', prop('String', 'Stat', 'DamageResist')))
    return effect(f, e, n, SCRIPT, flags=('Detrimental', 'NoMagnitude', 'FXPersist'), shader='04C6D8' + S,
                  script=vmad('ZEN_PO_OilStripSC', prop('String', 'Stat', 'MagicResist')))


POISON_KW = ('042509' + S, '05BD16' + S, '1093BB' + S, '001EA1' + EGO, NOSCHOOL)     # Sting's venom's


def silver_entries():
    """Silver Oil: an oiled undead takes what a silver weapon would deal, from any weapon of the player's. EGO's own
    numbers (XionSilverGhostDmg 001D3F, XionSilverUndeadDmg 001D26): ghosts x0.05 then x30 for silver, x15 bound weapons;
    other undead x2.15 +5 silver, x1.23 +1 bound. Silver weapons and silver arrows are left out: they have it already."""
    SILVER, BOUND, BOW = 'Keyword: 10AA1A' + S, 'Keyword: 0379E9' + S, 'Keyword: 01E715' + S
    ARROW = 'Keyword: 001D04' + EGO
    GHOST, UNDEAD = 'Keyword: 0D205E' + S, 'Keyword: 013796' + S
    kw = 'HasKeyword'
    c = lambda *a: cond(*a, ind='    ')
    oiled = c('HasMagicEffect', f'MagicEffect: {fk("Silver", "me")}', 1)
    ghost = oiled + c(kw, GHOST, 1)
    other = oiled + c(kw, UNDEAD, 1) + c(kw, GHOST)
    curse = c('HasMagicEffect', 'MagicEffect: 001D3B' + EGO)        # with Ghost Curse on, EGO's x0.05 is off
    noarrow = c('WornHasKeyword', ARROW)
    plain = c(kw, SILVER) + c(kw, BOUND) + c(kw, BOW)
    bound = c(kw, SILVER) + c(kw, BOUND, 1) + c(kw, BOW)
    bow = c(kw, SILVER) + c(kw, BOUND) + c(kw, BOW, 1)
    bbow = c(kw, SILVER) + c(kw, BOUND, 1) + c(kw, BOW, 1)
    out = ''
    for owner, weapon, target, mod, value in (
            (curse, plain, ghost, 'Multiply', 30), (curse, bound, ghost, 'Multiply', 2), (curse, bbow, ghost, 'Multiply', 2),
            (curse + noarrow, bow, ghost, 'Multiply', 30),
            ('', plain, other, 'Multiply', 2.15), ('', plain, other, 'Add', 5),
            ('', bound, other, 'Multiply', 1.75), ('', bound, other, 'Add', 4),
            ('', bbow, other, 'Multiply', 1.75), ('', bbow, other, 'Add', 4),
            (noarrow, bow, other, 'Multiply', 2.15), (noarrow, bow, other, 'Add', 5)):
        out += ('- MutagenObjectType: PerkEntryPointModifyValue\n  Conditions:\n'
                + (f'  - Conditions:\n{owner}' if owner else '')
                + f'  - RunOnTabIndex: 1\n    Conditions:\n{weapon}  - RunOnTabIndex: 2\n    Conditions:\n{target}'
                + f'  EntryPoint: ModAttackDamage\n  PerkConditionTabCount: 3\n  Modification: {mod}\n  Value: {value}\n')
    return out


def build_oil(oil, spec):
    name = f'{oil} Oil'
    ids = {k: fk(oil, k) for k in KEYS if k not in RETIRED}
    write('Statics', f'FormKey: {ids["stat"]}\nEditorID: ZEN_PO_Oil{oil}Vial\nObjectBounds:\n  First: -5, -5, 0\n  Second: 5, 5, 15\n'
                     f'Model:\n  File: {MESHES}Oil_{oil}.nif\nMaxAngle: 90\nUnused: 0x000000\n')
    write('Lights', f'FormKey: {ids["light"]}\nEditorID: ZEN_PO_Oil{oil}Light\nTime: -1\nRadius: 220\n'
                    f"Color: '#00{spec['light']}'\nFlags:\n- Dynamic\nFalloffExponent: 1\nFOV: 90\nNearClip: 1\nFlickerPeriod: 1\nFadeValue: 1.6\n")
    # --- the throw: Enderal's Starling Dummy chain, as Prophecy's grenades copy it
    t = english(one('Spells', '0F64A7'), name)
    t = sub1(sub1(t, r'^FormKey: .*$', f'FormKey: {ids["throwsp"]}'), r'^EditorID: .*$', f'EditorID: ZEN_PO_Oil{oil}ThrowSp')
    write('Spells', sub1(t, r'^- BaseEffect: 0F64A6:Skyrim\.esm$', f'- BaseEffect: {ids["throwme"]}'))
    t = english(one('MagicEffects', '0F64A6'), name)
    t = sub1(sub1(t, r'^FormKey: .*$', f'FormKey: {ids["throwme"]}'), r'^EditorID: .*$', f'EditorID: ZEN_PO_Oil{oil}ThrowME')
    write('MagicEffects', sub1(t, r'^Projectile: 0697F1:Skyrim\.esm$', f'Projectile: {ids["proj"]}'))
    t = english(one('Projectiles', '0697F1'), name)
    t = sub1(sub1(t, r'^FormKey: .*$', f'FormKey: {ids["proj"]}'), r'^EditorID: .*$', f'EditorID: ZEN_PO_Oil{oil}Proj')
    t = sub1(t, r'^  File: Enderal\\Magic\\StarlingDummyProjectile\.nif$', f'  File: {MESHES}Oil_{oil}.nif')
    t = sub1(t, r'^ObjectBounds:\n.*\n.*$', 'ObjectBounds:\n  First: -5, -5, 0\n  Second: 5, 5, 15')
    t = sub1(t, r'^Speed: 1000$', f'Speed: 1000\nLight: {ids["light"]}')
    write('Projectiles', sub1(t, r'^Explosion: 069836:Skyrim\.esm$', f'Explosion: {ids["exp"]}'))
    write('Explosions', f'FormKey: {ids["exp"]}\nEditorID: ZEN_PO_Oil{oil}Exp\nModel:\n  File: {spec["model"]}\n'
                        f'Light: {ids["light"]}\nSound1: 05C236:Skyrim.esm\nSound2: {spec["sound"]}\n'
                        + (f'ImpactDataSet: {spec["impact"]}\n' if spec['impact'] else '')
                        + f'PlacedObject: {ids["burst"]}\nRadius: {RADIUS:g}\nFlags:\n- 0x1\n- AlwaysUsesWorldOrientation\n'
                        '- IgnoreLosCheck\n- IgnoreImageSpaceSwap\n- NoControllerVibration\nSoundLevel: Normal\n')
    p = prop('String', 'Label', name) + prop('Object', 'Main', ids['spell'])
    lesser = {'Ice': 'freezesp', 'Shock': 'stunsp'}.get(oil)
    if lesser:
        p += prop('Object', 'Lesser', fk('', lesser))
    if oil == 'Poison':
        p += objs('Ramp', [fk('', f'layer{i}') for i in (1, 2, 3)])
    if oil in DMG:
        p += prop('Float', 'DamageBase', DMG[oil][0]) + prop('Float', 'DamagePerSkill', DMG[oil][1])
    if oil == 'Silver':
        p += prop('Bool', 'UndeadOnly', 'True')
    p += (prop('Float', 'Radius', f'{RADIUS:g}') + prop('Object', 'Shards', '147206' + S) + prop('Object', 'ActorTypeBoss', '090CA9' + S)
          + prop('Object', 'ActorTypeUndead', '013796' + S) + prop('Object', 'ActorTypeGhost', '0D205E' + S))
    write('Activators', f'FormKey: {ids["burst"]}\nEditorID: ZEN_PO_Oil{oil}Burst\n' + vmad('ZEN_PO_OilBurstSC', p)
          + "ObjectBounds:\n  First: -7, -6, 0\n  Second: 6, 7, 27\nModel:\n  File: Effects\\FXEmptyObject.nif\nMarkerColor: '#00CC4C33'\nFlags: []\n")
    # --- what it does
    mag, dur = {'Fire': (DMG['Fire'][0], FIRE_S), 'Shock': (DMG['Shock'][0], SHOCK_S), 'Poison': (DMG['Poison'][0], RAMP_STEP * 4),
                'Ice': (SLOW, ICE_S), 'Corrosive': (0, STRIP_S), 'Silver': (0, SILVER_S)}[oil]
    write('Spells', spell(ids['spell'], f'ZEN_PO_Oil{oil}Sp', name, [(ids['me'], mag, dur)]))
    write('MagicEffects', oil_effect(oil))
    # --- the brewed vial and its recipe
    item, what = spec['add']
    assert re.search(r'^    String: .?' + what + r'.?$', next(read(f) for d in ('Ingredients', 'MiscItems')
                     for f in glob.glob(f'{BASE}/{d}/* - {item}_Skyrim.esm.yaml')), re.M), (item, what)
    write('MiscItems', f'FormKey: {fk("", "vial" + oil)}\nEditorID: ZEN_PO_Oil{oil}Item\nObjectBounds:\n  First: -5, -5, 0\n  Second: 5, 5, 15\n'
          + loc('Name', name) + f'Model:\n  File: {MESHES}Oil_{oil}.nif\nPickUpSound: 03EDBD:Skyrim.esm\nPutDownSound: 03EDC0:Skyrim.esm\n'
          'Keywords:\n- 08CDED:Skyrim.esm\nValue: 12\nWeight: 0.2\n')
    parts = sorted((LUBE_OIL, item + S))
    write('ConstructibleObjects', f'FormKey: {fk("", "recipe" + oil)}\nEditorID: ZEN_PO_Recipe{oil}Oil\nItems:\n'
          + ''.join(f'- Item:\n    Item: {x}\n    Count: 1\n' for x in parts)
          + 'Conditions:\n' + cond('HasPerk', f'Perk: {EXPERIMENTER}', 1, ind='')
          + f'CreatedObject: {fk("", "vial" + oil)}\nWorkbenchKeyword: {fk("", "benchkw")}\nCreatedObjectCount: {YIELD}\n')


def shared():
    write('Spells', spell(fk('', 'freezesp'), 'ZEN_PO_OilIceFreezeSp', 'Ice Oil', [(fk('', 'freezeme'), 0, FREEZE_S)]))
    write('MagicEffects', effect(fk('', 'freezeme'), 'ZEN_PO_OilIceFreezeME', 'Frozen', SCRIPT, flags=('Detrimental', 'NoMagnitude'),
          script=vmad('ZEN_PO_OilFreezeSC', prop('Object', 'MagicNoFreeze', '0EEE66' + S) + prop('Object', 'IceShader', '0DC20E' + S)
                      + prop('Object', 'FreezeSound', '10A6A0' + S))))
    write('Spells', spell(fk('', 'stunsp'), 'ZEN_PO_OilShockStunSp', 'Shock Oil', [(fk('', 'stunme'), 0, STUN_S)]))
    write('MagicEffects', effect(fk('', 'stunme'), 'ZEN_PO_OilShockStunME', 'Stunned', ARCH + '  ActorValue: Paralysis\n  Type: Paralysis\n',
          flags=('Recover', 'NoMagnitude', 'FXPersist'), keywords=('01EA70' + S,), shader='057C67' + S,
          conditions=cond('HasKeyword', 'Keyword: 035D59' + S, ind='') + cond('HasKeyword', 'Keyword: 0F23C5' + S, ind='') + cond('GetRestrained', ind='')))
    for i in (1, 2, 3):
        write('Spells', spell(fk('', f'layer{i}'), f'ZEN_PO_OilPoisonLayer{i}Sp', 'Poison Oil',
                              [(fk('', 'layerme'), DMG['Poison'][0], RAMP_STEP * (4 - i))]))
    write('MagicEffects', effect(fk('', 'layerme'), 'ZEN_PO_OilPoisonLayerME', 'Poison Oil', HEALTH, flags=DOT + ('HideInUI',),
                                 keywords=POISON_KW, resist='PoisonResist'))
    q = fk('', 'mainquest')
    write('Quests', f'FormKey: {q}\nEditorID: ZEN_PO_ConcoctionsQuest\n'
          + vmad('ZEN_PO_ConcoctionsSC', prop('Object', 'PlayerRef', PLAYER) + prop('Object', 'Experimenter', EXPERIMENTER)
                 + prop('Object', 'ThrowPower', fk('', 'throw')) + prop('Object', 'Picker', fk('', 'picker'))
                 + objs('Vials', [fk('', 'vial' + o) for o in OILS]) + objs('Throws', [fk(o, 'throwsp') for o in OILS])
                 + prop('Object', 'MeditationLocation', '05BD1F' + S))
          + f"  FileName: ''\n  Aliases:\n  - Property:\n      Name: ''\n      Object: {q}\n      Alias: 0\n    Scripts:\n    - Name: ZEN_PO_ConcoctionsPlayerSC\n"
          'Flags:\n- StartGameEnabled\nPriority: 20\nNextAliasID: 1\nAliases:\n- Name: Player\n  Flags: []\n'
          f'  ForcedReference: {PLAYER}\n  VoiceTypes: Null\n')
    # --- the power
    icon = fk('Fire', 'stat')
    write('MagicEffects', f'FormKey: {fk("", "throwgate")}\nEditorID: ZEN_PO_ThrowConcoctionME\n'
          + vmad('ZEN_PO_ConcoctionThrowSC', prop('Object', 'Owner', q)) + loc('Name', 'Throw Concoction')
          + f'MenuDisplayObject: {icon}\nFlags:\n- NoMagnitude\n- NoArea\n- NoDuration\n- Painless\nArchetype:\n{SCRIPT}'
          'CastType: FireAndForget\nDualCastScale: 1\nCastingSoundLevel: Silent\nSounds: []\n'
          + loc('Description', 'Throw one of the concoctions you brewed at an alchemy bench. Hold the key to choose which oil is thrown.'))
    write('Spells', f'FormKey: {fk("", "throw")}\nEditorID: ZEN_PO_ThrowConcoction\n' + loc('Name', 'Throw Concoction')
          + f'MenuDisplayObject: {icon}\nEquipmentType: 025BEE:Skyrim.esm\n' + loc('Description', '')
          + f'Flags:\n- IgnoreResistance\n- NoAbsorbOrReflect\nType: LesserPower\nCastType: FireAndForget\nEffects:\n- BaseEffect: {fk("", "throwgate")}\n  Data: {{}}\n')
    button = lambda text, conds='': '- ' + loc('Text', text, '  ')[2:] + ('  Conditions:\n' + conds if conds else '')
    carried = lambda o: cond('GetItemCount', f'ItemOrList: {fk("", "vial" + o)}', 1, 'GreaterThanOrEqualTo')
    write('Messages', f'FormKey: {fk("", "picker")}\nEditorID: ZEN_PO_ConcoctionPicker\n'
          + loc('Description', 'Which concoction do you want to throw?   ' + '   '.join(f'{o}: %.0f' for o in OILS))
          + loc('Name', 'Concoctions') + 'INAM: 0x00000000\nFlags:\n- MessageBox\nMenuButtons:\n'
          + ''.join(button(o, carried(o)) for o in OILS) + button('Cancel'))


def bench():
    """The concoction bench, after SureAI's _00E_Dismantling_Smelter and its ref in the ability cell."""
    write('Keywords', f'FormKey: {fk("", "benchkw")}\nEditorID: ZEN_PO_CraftingConcoctions\nColor: \'#00000000\'\n')
    t = read(glob.glob(f'{FS_BASE}/Furniture/_00E_Dismantling_Smelter - *.yaml')[0])
    t = english(sub1(sub1(t, r'^FormKey: .*$', f'FormKey: {fk("", "bench")}'), r'^EditorID: .*$', 'EditorID: ZEN_PO_ConcoctionBench'), 'Concoctions')
    t = sub1(t, r'^VirtualMachineAdapter:\n(?:  .*\n)*', '')
    t = sub1(t, r'^- 02F336:Enderal - Forgotten Stories\.esm$', f'- {fk("", "benchkw")}')
    assert 'BenchType: CreateObject' in t and 'Markers:' not in t
    write('Furniture', t)
    src = read(f'{FS_BASE}/{CELL}/RecordData.yaml')
    head = src[:src.index('Persistent:\n')]
    ref = (f'Persistent:\n- MutagenObjectType: PlacedObject\n  FormKey: {fk("", "benchref")}\n  MajorRecordFlagsRaw: 1024\n'
           f'  EditorID: ZEN_PO_ConcoctionBenchREF\n  SkyrimMajorRecordFlags:\n  - 0x400\n  Base: {fk("", "bench")}\n'
           '  Placement:\n    Position: 2314.3115, 2850.4253, 5676.937\n')
    files = {f'{CELL}/RecordData.yaml': head + ref}
    for g in ('Cells', 'Cells/2', 'Cells/2/2'):
        files[f'{g}/GroupRecordData.yaml'] = read(f'{FS_BASE}/{g}/GroupRecordData.yaml')
    for rel, text in files.items():
        p = f'{OUT}/{rel}'
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8', newline='').write(text.replace('\n', '\r\n'))


def host():
    """Experimenter: base Enderal's record (nothing in the list overrides it) + the bench choices + Silver Oil's damage."""
    script = 'PRKF_ZEN_PO_Experimenter_00069D16'
    text = '\r\n'.join((                # short lines: the message box wraps at about 45 characters
        'Weapon poisons last twice as long. Ambrosia can be made at spectralizing tables.',
        '',
        'CONCOCTIONS',
        'Brew oils at any alchemy bench and throw them.',
        '',
        'Fire: burns*',
        'Ice: slows, freezes weaker enemies',
        'Shock: damages*, stuns weaker enemies',
        'Poison: damage that keeps growing*',
        'Corrosive: strips all armor',
        'Silver: any weapon wounds the undead',
        '',
        '* Stronger with your Alchemy skill'))
    assert '%' not in text
    t = one('Perks', '069D16')
    t = sub1(t, r'^Name:\n(?:  .*\n)*', loc('Name', 'Vagrant: Experimenter'))
    t = sub1(t, r'^Description:\n(?:  .*\n)*', loc('Description', text))
    t = sub1(t, r'^Name:$', f'VirtualMachineAdapter:\n  Scripts:\n  - Name: {script}\n    Properties:\n' + prop('Object', 'ConcoctionBench', fk('', 'benchref'))
             + f'  ScriptFragments:\n    FileName: {script}\n    Fragments:\n'
             + ''.join((f'    - FragmentIndex: {i}\n      ' if i else '    - ') + f'Unknown2: 1\n      ScriptName: {script}\n      FragmentName: Fragment_{i}\n' for i in (0, 1, 2))
             + 'Name:')
    # SureAI's conditions: not as a werewolf, not while placing furniture; and never over his own quest potions' choice
    dis = one_fs('Perks', '014CFA')
    own = re.search(r'^  - Conditions:\n(?:    .*\n)+', dis, re.M)[0]
    own += ''.join(cond('HasPerk', f'Perk: {x}:Enderal - Forgotten Stories.esm', ind='    ') for x in ('014CF6', '014CF7'))
    target = '  - RunOnTabIndex: 1\n    Conditions:\n' + cond('GetIsObjectType', 'FormType: Furniture', 1, ind='    ') + cond('HasKeyword', 'Keyword: 04F6E6' + S, 1, ind='    ')
    if not t.endswith('\n'):
        t += '\n'
    for i, (label, frag, replace) in enumerate((('Return', 2, True), ('Brew concoctions', 1, False), ('Brew potions', 0, False))):
        flags = ('    Flags:\n    - ReplaceDefault\n' if replace else '') + (f'    FragmentIndex: {frag}\n' if frag else '')
        t += ('- MutagenObjectType: PerkEntryPointAddActivateChoice\n' + (f'  Priority: {i}\n' if i else '') + '  Conditions:\n' + own + target
              + loc('ButtonLabel', label, '  ') + ('  Flags:\n' + flags if flags else '') + '  EntryPoint: Activate\n  PerkConditionTabCount: 2\n')
    write('Perks', t + silver_entries())
    m = one('Messages', '069D93')
    m = sub1(m, r'^Name:\n(?:  .*\n)*', loc('Name', 'Vagrant: Experimenter'))
    m = sub1(m, r'^Description:\n(?:  .*\n)*', loc('Description', text))
    write('Messages', m)


def one_fs(kind, fid):
    hits = glob.glob(f'{FS_BASE}/{kind}/* - {fid}_*.yaml')
    assert len(hits) == 1, (kind, fid, hits)
    return read(hits[0])


def main():
    burst = read('src/PerkOverhaul/Scripts/source/ZEN_PO_OilBurstSC.psc')
    assert 'GetActorValue("Alchemy")' in burst
    assert len(OILS) == 6, 'ZEN_PO_ConcoctionsSC.Pick passes six counts'
    # the first build's memory stars: only this generator ever wrote a worldspace here
    shutil.rmtree(f'{OUT}/Worldspaces/Akropolis - 0A7FB9_Skyrim.esm', ignore_errors=True)
    if os.path.isdir(f'{OUT}/Worldspaces') and not os.listdir(f'{OUT}/Worldspaces'):
        os.rmdir(f'{OUT}/Worldspaces')
    for f in glob.glob(f'{OUT}/*/ZEN_PO_*.yaml'):               # our own earlier output only
        if int(re.search(r' - (\w{6})_', f)[1], 16) >= FIRST:
            os.remove(f)
    for oil, spec in OILS.items():
        build_oil(oil, spec)
    shared()
    bench()
    host()
    print(f'last ID 0x{max(IDS.values()):X}')


if __name__ == '__main__':
    main()
