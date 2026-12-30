"""Rebuild the MO2 mod `Zenderal - Sorcery Bladestaff`: OAR user.json overlays over the UNTOUCHED Dragon Age Staff
Moveset (Surge101ex, Nexus 115496, MO2 mod `DA Staff Moveset Enhanced OAR - Stances`, its plugin never loaded) and
the Payload Interpreter ini that maps the clips' $DAS* tags onto Enderal's spells.

The moveset's nine folders (2147481201-1209) each hold one element's warhammer set (5 attacks, 7 power attacks, idle,
equip, arm blends, sprint, step dodges), annotated `PIE.$DAS<element><n>`; the mod's own ini maps those tags onto
Skyrim / DLC / third-party spells, most of which Enderal lacks, and its conditions want the mod's attunement stones
(DAstaffAnimation.esp, unticked) + a warhammer + no Stances perk.

This overlay:
  - a user.json per folder: the used folders (ELEMENTS) replace the conditions with [right hand has ZP_Bladestaff,
    the player, HasPerk the element's attunement talent, ZP_Prophecy_Bladestaff_Attunement == n] (OAR CompareValues, Value B a global by form); folders of
    elements not (yet) wired are disabled with never-true conditions. Priorities kept (2147481201+: above every FHR,
    Stance and RaySense set); FHR's special submods are a later step (LSdF's fhr_negations).
  - SKSE/PayloadInterpreter/Config/DAstaff.ini: SAME NAME as the mod's, so MO2 shadows it (PI reads every ini in the
    folder; two definitions of one tag would both load). @CAST fields (D7ry's spellCastHandler.cpp):
    FormID | plugin | effectiveness | magnitude override (0 = the spell's own) | self-target | Health req | Health cost |
    Stamina req | Stamina cost | Magicka req | Magicka cost; the requirement is checked before the cast (silently
    refused below it), the cost is damage to the value after it.
  - --enable ticks the overlay and both source mods in the MO2 profile (refused while Mod Organizer runs).

Rerun after a moveset update, a Prophecy ID change (KW/GLOB below) or a spell-table change.

    python -I src/SorceryBladestaff/tools/01-build-overlay.py [--enable] [--profile Ultra]
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
BS = chr(92)
SOURCE_MOD = 'DA Staff Moveset Enhanced OAR - Stances'
STAFF_MOD = 'Bladestaff of Skyrim'
OVERLAY_MOD = 'Zenderal - Sorcery Bladestaff'
OAR_REL = 'meshes/actors/character/animations/OpenAnimationReplacer/Dragon Age Staff Moveset'
INI_REL = 'SKSE/PayloadInterpreter/Config/DAstaff.ini'
PROPHECY = 'Zenderal - Prophecy.esp'
KW = 'B95'            # ZP_Bladestaff (Prophecy 01-build-trees.py BLADESTAFF 'kw')
GLOB = 'B97'          # ZP_Prophecy_Bladestaff_Attunement ('glob')
# the attunement talents (Prophecy SORC_LATE_NODES 'sor12'-'sor15', 0xB9E-0xBA1): a live folder also wants its perk
PERKS = {1: 'B9E', 2: 'B9F', 3: 'BA0'}
MISTY_STEP = 'BC6'   # Misty Step ('sor19', Prophecy SORC_LATE_NODES_3): the moveset's dodge clips play only with it
# our own OAR submod holding the moveset's dodge clips (copied byte for byte from the first element folder: Wabbajack
# matches them to the player's own moveset download), gated on Misty Step; above every element folder
DODGE_FOLDER = '2147481210'
SHVL = 'Shatterveil.esp'
K01 = 'KittySpellPack01.esl'
FS = 'Enderal - Forgotten Stories.esm'
SKY = 'Skyrim.esm'
K02 = 'KittySpellPack02.esl'
SNV = 'Supernova.esl'

# folder -> (tag prefix, attunement value); the five other folders (wind c, earth e, water w, shadow sh, light l) are
# disabled: their Skyrim spell packs are not in the list
FOLDERS = {'2147481201': ('s', 3), '2147481202': ('f', 1), '2147481203': ('i', 2), '2147481209': ('a', 4)}
ALL_FOLDERS = [f'21474812{n:02d}' for n in range(1, 10)]
# the elements wired so far: the others' folders stay disabled even though the attune power offers them
ELEMENTS = {'f', 'i', 's'}

# tag -> (FormID, plugin, effectiveness, magnitude override, self, Mana cost) ; Mana requirement = cost.
# Flame: light attacks 1-4 and the first of attack 5 = f1, attack 5's second bolt = f2; power attacks 1,2 = f3,
# 3 = f4, 4 = f5, 5 = f12 (cloak) + f10 (storm), 6 = f11, 7 = f6 (the summon slot)
SPELLS = {
    'f1': ('012FD0', SKY, 1, 0, 0, 6),      # _12E_SpellFireBolt_NPC (20 fire)
    'f2': ('00DBBF', FS, 1, 0, 0, 10),      # _38E_SpellFireBolt_NPC (47 fire)
    'f3': ('01C789', SKY, 1, 0, 0, 20),     # _21E_SpellFireball_NPC (35 fire, 15 radius)
    'f4': ('03F9ED', SKY, 1, 0, 0, 25),     # VoiceFireBreath3 (90 fire cone)
    'f5': ('0D488A', SKY, 1, 0, 0, 30),     # VoiceFireboltStorm (a volley of bolts)
    'f6': ('137447', SKY, 1, 0, 1, 40),     # _16E_SpellSummonFireElemental (self: a summon lands at the caster)
    'f10': ('117943', SKY, 1, 0, 0, 45),    # _00E_AdilaFireStorm (20 x 2 s / 100 + 20 / 65 + 10 / 25 radius)
    'f11': ('000829', K02, 1, 0, 0, 35),    # Wildfire (Prophecy's sor4: Kittytail's Flare Storm, homing fire)
    'f12': ('000BAE', PROPHECY, 1, 0, 1, 15),    # Prophecy's copy of _50E_SpellFireCloak (35 / 60 s) with Xyn's cloak art, no mist shader
    # Frost: i1 lights, i2 attack 5's second; powers 1,2 = i3, 3 = i4, 4 = i5, 5 = i12 (skin) + i10 (blizzard), 6 = i11, 7 = i6
    'i1': ('02B96C', SKY, 1, 0, 0, 6),      # _04E_SpellIceSpike_NPC
    'i2': ('00DC05', FS, 1, 0, 0, 10),      # _38E_SpellIceSpike_NPC
    'i3': ('00DC07', FS, 1, 0, 0, 20),      # _48E_SpellIceSpike_NPC
    'i4': ('0EFC5F', SKY, 1, 0, 0, 25),     # WispVolley
    'i5': ('045F9C', SKY, 1, 0, 0, 30),     # _31E_SpellFrostwind_NPC
    'i6': ('137446', SKY, 1, 0, 1, 40),     # _12E_SpellSummonIceElemental
    'i10': ('000BBD', PROPHECY, 1, 0, 1, 45),    # Prophecy's copy of _60E_FS_Mystical_Blizzard (self-centred) without the camera shake (2026-12-11)
    'i11': ('09CAF2', SKY, 1, 0, 0, 35),    # VoiceIceForm3
    'i12': ('000BAF', PROPHECY, 1, 0, 1, 15),    # Prophecy's copy of _50E_SpellWinterSkin
    # Storm: the same slots; 7 = Twin Effigies (the apprentice tier spell, self), 5 = cowl + a storm of chain lightning
    's1': ('000BCB', PROPHECY, 1, 0, 0, 6),      # Prophecy's copy of _18E_SpellBlazingSpark_NPC on the chain's beam (2026-12-11: the FS spell's own beam ShockBoltAim never launched from the right hand; 02DD29, EGO's NPCLightningBolt, same effect, same silence)
    's2': ('000BCC', PROPHECY, 1, 0, 0, 10),     # Prophecy's copy of _28E_SpellBlazingSpark_NPC
    's3': ('045F9D', SKY, 1, 0, 0, 20),     # _05E_SpellChainLightning
    's4': ('0E98A3', SKY, 1, 0, 0, 25),     # StormCallLightningBolt03 (a bolt from the sky)
    's5': ('000BCD', PROPHECY, 1, 0, 0, 30),     # Prophecy's copy of _48E_SpellBlazingSpark_NPC
    's6': ('000F10', SHVL, 1, 0, 1, 40),    # shvl_TwinDecoysApprenticeSpell (Twin Effigies; a Storm Atronach summon stood here for 20 minutes on 2026-12-11, Prophecy 0xBC7-0xBC9 retired)
    's10': ('00DB7E', FS, 1, 0, 0, 45),     # _54E_SpellChainLightning_NPC
    's11': ('0101A3', FS, 1, 0, 0, 35),     # _30E_SpellWallOfLightning_NPC
    's12': ('000BB0', PROPHECY, 1, 0, 1, 15),    # Prophecy's copy of _05E_SpellLightningCowl
    # the fourth element ('a', the moveset's arcane clips) is unmapped since 2026-12-11: F4 / no stance = plain melee
}
# $DASd (the moveset's step dodges / forward roll) is unmapped: the list dodges with Dynamic Dodge's clips, so Shatter
# Step is cast by ZenProphecyRage.dll 1.22.0 on every TKDodge* start instead ('bladestaffDodge' in its JSON)
UNMAPPED = {'$DASd'}
# the moveset's dodge clips, disabled per animation in every folder's user.json and re-homed in DODGE_FOLDER (see main)
DODGE_CLIPS = ('TkDodge/StepDodgeBack.hkx', 'TkDodge/Stepdodgeforward.hkx', 'TkDodge/StepDodgeLeft.hkx', 'TkDodge/StepDodgeRight.hkx', 'sneakrun_forwardroll.hkx')
# Storm's aimed spells are every one a BEAM projectile (Enderal's shock bolts, chain lightning, the storm-call bolt, the
# wall), and Payload Interpreter casts from the actor's kInstant caster, whose node gives a beam no forward: the clips
# played and nothing left the staff (curator 2026-12-10, fire/frost/star missiles fine). ZenProphecyRage.dll 1.23.0 casts
# these from the RIGHT-HAND caster instead (the staff hand), paying the same Mana; they are written to its JSON, not the ini.
DLL_CAST = {'s1', 's2', 's3', 's4', 's5', 's10', 's11'}
# 2026-12-11 (curator: "add the different spells from the combos as additional talent unlocks"): EVERY cast is the DLL's
# (1.28.0; self spells from the instant caster, as PI did), each gated on a Prophecy talent: the attunement gives the
# lights + powers 1-2, a second talent powers 3-4, a third power 5 (the cloak pair), the element's own spell talent
# powers 6-7 (the summon slot). Perk IDs are read from Prophecy's YAML by EditorID. A locked cast = a plain swing.
DLL_CAST = set(SPELLS)
# 2026-12-11 (curator: "Flame attunement on its own just loops the light attack and power attack ... each talent from then on
# proceeds the last ... eventually all the moveset is unlocked"): a LINEAR line per element, four stages. The clips chain
# themselves (light 1 -> pa6, light 2 -> pa3, light 3 -> pa7, light 4 -> pa4, light 5 -> pa5; pa1 -> 2 -> 3 -> 4 -> 5 -> 1;
# attack1 -> 2 -> 3 -> 4 -> 5, read from their MCO_nextattack / MCO_nextpowerattack payloads); the DLL (1.31.0) clamps a
# light attack past the stage's reach and a power attack outside its set to slot 1 as the attack starts, so a stage is
# one loop (attunement), the first combo (3 + 3), the full combo (5 + 5), or all seven power attacks (the spell talent)
STAGES = {'f': ('FlameAttunement', 'BreathofFlame', 'MantleofFlame', 'Wildfire'),
          'i': ('FrostAttunement', 'Frostwind', 'WinterSkin', 'FrostSpires'),
          's': ('StormAttunement', 'StormCall', 'LightningCowl', 'TwinEffigies')}
# the staff's cast effectiveness by Elementalism: a straight line from 'min' at skill 'from' to 'max' at 'to' (curator 2026-12-11:
# "make it a smooth curve"; the four brackets 25/50/75/100% came first)
MANA_MULT = 1.0   # every cast's Mana cost over the table (1.5 tried 2026-12-11 for "a little higher", reverted the same hour at the curator's word)
# 'power' bends the line: effectiveness = min + (max - min) * progress ** power (2 keeps the mid skills weak: 0.15 -> 0.26 at 25,
# 0.36 at 50, 0.63 at 75, 1.0 at 100; curator 2026-12-11: "lower the damage scaling even more" after 0.30 at Elementalism 8)
ELEMENTALISM_CURVE = {'min': 0.15, 'max': 1.0, 'from': 1, 'to': 100, 'power': 2.0}
STAGE_LIGHTS = (2, 3, 5, 5)                                     # light attacks the stage reaches (attunement: the first two, curator 2026-12-11)                                     # light attacks the stage reaches
STAGE_POWERS = ((1,), (1, 2, 3), (1, 2, 3, 4, 5), (1, 2, 3, 4, 5, 6, 7))   # power-attack slots the stage allows
GATES = {}
for prefix, names in STAGES.items():
    for name, tags in zip(names, (('1', '3'), ('4',), ('2', '5', '12', '10'), ('11', '6'))):
        GATES[name] = tuple(prefix + tag for tag in tags)
TAG_GATE = {tag: name for name, tags in GATES.items() for tag in tags}
assert set(TAG_GATE) == set(SPELLS), set(SPELLS) ^ set(TAG_GATE)


def prophecy_perk(name):
    """the Prophecy talent's FormID (hex, local) from its serialized Perk record's file name"""
    p = glob.glob(os.path.join(ROOT, 'src', 'Prophecy', 'ProphecyESP', 'Perks', f'ZP_Prophecy_{name} - *_Zenderal - Prophecy.esp.yaml'))
    assert len(p) == 1, (name, p)
    return os.path.basename(p[0]).split(' - ')[1].split('_')[0]
DLL_JSON_REL = 'SKSE/Plugins/ZenProphecyRage.bladestaff.json'
# Shatterveil's dash dodge is the staff's dodge (DLL 1.24.0): its key must be set, so the list's copy of Shatterveil.ini
# (in Zenderal - Settings, which outranks Shatterveil) is the mod's own ini with iDashKey = F24 (118), a key nobody has.
# The DLL presses it on the TK dodge. Rerun after a Shatterveil update (its ini gains lines).
SHVL_INI_REL = 'SKSE/Plugins/Shatterveil.ini'
SHVL_MOD = 'Shatterveil'
SETTINGS_MOD = 'Zenderal - Settings'
DASH_KEY = 118
# The dash as the staff's dodge (curator 2026-12-10: "shard effect > invis / dodge motion / mist trail > shard effect /
# player un-invis", "jarring, not fluid"): free of Stamina (the TK dodge it replaces is dropped before TK charges; a
# refused dash = no dodge at all, seen in the log), no comet light / trail shards / glints / ripple / blur in flight (the
# body is to be unseen between the two shatters), the fewest comet shards the mod allows, a slower crossing
# the effigies' Health (curator 2026-12-10: "give them the same HP / duration as the Storm atronach would"): Shatterveil's
# fHealth*TwinEffigies = % of the player's max Health an effigy takes before it shatters (0-300); 30/45/65/110 shipped
EFFIGY_INI = {'fHealthTwinEffigies': 100, 'fHealthAdeptTwinEffigies': 125, 'fHealthExpertTwinEffigies': 150,
              'fHealthMasterTwinEffigies': 200}
DASH_INI = {'iDashKey': DASH_KEY, 'fDashStamina': 0, 'iDashLowStamina': 1, 'iDashShards': 16, 'iDashLight': 0,
            'iDashTrailShards': 0, 'bDashTrailGlints': 0, 'bDashRipple': 0, 'iDashBlur': 0, 'fDashTravelTime': 0.30}


def write_shatterveil_ini(t):
    src = os.path.join(t['modsDir'], SHVL_MOD, *SHVL_INI_REL.split('/'))
    raw = open(src, encoding='utf-8').read()
    out = raw
    for key, val in EFFIGY_INI.items():
        pat = re.compile(r'^(%s) = [^\r\n]*$' % re.escape(key), re.M)
        assert len(pat.findall(out)) == 1, (key, src)
        out = pat.sub(lambda m: f'{m.group(1)} = {val}', out)
        assert f'\n{key} = {val}\r' in out or f'\n{key} = {val}\n' in out, key
    dst = os.path.join(t['modsDir'], OVERLAY_MOD, *SHVL_INI_REL.split('/'))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, 'w', encoding='utf-8', newline='') as fh:
        fh.write(out)
    print(f'{SHVL_INI_REL} -> overlay mod ({len(EFFIGY_INI)} effigy health settings; rerun after a Shatterveil update)')


def tools():
    with open(os.path.join(ROOT, '.claude', 'config', 'tools.json'), encoding='utf-8') as f:
        return json.load(f)


def mo2_running():
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq ModOrganizer.exe'], capture_output=True, text=True).stdout
    return 'ModOrganizer.exe' in out


def folder_tags(path):
    tags = set()
    for f in glob.glob(os.path.join(path, '*.hkx')) + glob.glob(os.path.join(path, '*', '*.hkx')):
        with open(f, 'rb') as fh:
            tags |= {m.decode() for m in re.findall(rb'\$DAS[a-z]+\d*', fh.read())}
    return tags


def cond_keyword():
    return {'condition': 'IsEquippedHasKeyword', 'requiredVersion': '1.0.0.0',
            'Keyword': {'editorID': 'ZP_Bladestaff'}, 'Left hand': False}   # by EditorID, as the list's own configs do


def cond_player():
    return {'condition': 'IsActorBase', 'requiredVersion': '1.0.0.0', 'Actor base': {'pluginName': SKY, 'formID': '7'}}


def cond_effigy():
    return {'condition': 'IsActorBase', 'requiredVersion': '1.0.0.0', 'Actor base': {'pluginName': SHVL, 'formID': 'F01'}}   # shvl_DecoyBase


def cond_effigy_faction():
    return {'condition': 'IsInFaction', 'requiredVersion': '1.0.0.0', 'Faction': {'pluginName': SHVL, 'formID': '800'}}   # Shatterveil's decoy faction (the Rage DLL's IsEffigy test)


def cond_attunement(n):
    return {'condition': 'CompareValues', 'requiredVersion': '1.0.0.0', 'Value A': {'value': float(n)},
            'Comparison': '==', 'Value B': {'form': {'pluginName': PROPHECY, 'formID': GLOB}}}


def cond_perk(n):
    return {'condition': 'HasPerk', 'requiredVersion': '1.0.0.0', 'Perk': {'pluginName': PROPHECY, 'formID': PERKS[n]}}


def cond_perk_id(formid):
    return {'condition': 'HasPerk', 'requiredVersion': '1.0.0.0', 'Perk': {'pluginName': PROPHECY, 'formID': formid}}


def cond_attuned():
    return {'condition': 'CompareValues', 'requiredVersion': '1.0.0.0', 'Value A': {'value': 0.0},
            'Comparison': '<', 'Value B': {'form': {'pluginName': PROPHECY, 'formID': GLOB}}}


def write_dodge_submod(src, out_mod):
    """2026-12-11 (curator, with Misty Step learned: 'still does the standard dodge, it should do the magical dodge'):
    the element folders' dodge clips are disabled per animation (no per-animation conditions in OAR), so the four clips get a
    submod of their own with the talent in its conditions. Copied from the first element folder (all three hold the same bytes)."""
    first = os.path.join(src, sorted(FOLDERS)[0])
    dst = os.path.join(out_mod, *OAR_REL.split('/'), DODGE_FOLDER)
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    copied = 0
    for rel in DODGE_CLIPS:
        f = os.path.join(first, *rel.split('/'))
        assert os.path.isfile(f), f
        o = os.path.join(dst, *rel.split('/'))
        os.makedirs(os.path.dirname(o), exist_ok=True)
        shutil.copyfile(f, o)
        assert open(f, 'rb').read() == open(o, 'rb').read()
        copied += 1
    cfg = {'name': 'Misty Step dodge', 'description': 'Zenderal - Sorcery Bladestaff overlay (01-build-overlay.py): the Dragon Age Staff Moveset dodge clips, with the Misty Step talent',
           'priority': int(DODGE_FOLDER), 'overrideAnimationsFolder': '',
           'conditions': [cond_keyword(), cond_player(), cond_attuned(), cond_perk_id(MISTY_STEP)]}
    with open(os.path.join(dst, 'config.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(cfg, fh, indent=1)
    return copied


NEVER = {'condition': 'IsActorBase', 'requiredVersion': '1.0.0.0', 'Actor base': {'pluginName': SKY, 'formID': '7'},
         'negated': True}


def build_ini():
    lines = ['; Zenderal - Sorcery Bladestaff: the Dragon Age Staff Moveset clips\' $DAS* tags on Enderal\'s spells.',
             '; Generated by src/SorceryBladestaff/tools/01-build-overlay.py (same file name as the moveset\'s own ini, so',
             '; MO2 shadows it). Mana: Magicka requirement = cost (the last two fields).', '']
    for tag, (fid, plugin, eff, mag, self_, mana) in SPELLS.items():
        if tag in DLL_CAST:
            lines.append(f'; $DAS{tag}: cast by ZenProphecyRage.dll (gated on the talent {TAG_GATE[tag]}), see {DLL_JSON_REL}')
            continue
        lines.append(f'$DAS{tag} = @CAST|0X{fid}|{plugin}|{eff}|{mag}|{self_}|0|0|0|0|{mana}|{mana}')
    lines.append('')
    return '\n'.join(lines) + '\n'


def build_dll_json():
    casts = {}
    for tag in sorted(DLL_CAST):
        fid, plugin, eff, mag, self_, mana = SPELLS[tag]
        mana = round(mana * MANA_MULT)
        casts[f'$DAS{tag}'] = {'plugin': plugin, 'id': fid, 'mana': mana, 'self': bool(self_),
                               'perk': {'plugin': PROPHECY, 'id': prophecy_perk(TAG_GATE[tag]), 'name': TAG_GATE[tag]}}
    # (a 1.29.0 'powerGates' clamp of the combo stage itself was built and reverted the same hour: not what the curator meant)
    stages = {}
    for el, prefix in ((1, 'f'), (2, 'i'), (3, 's')):
        stages[str(el)] = [{'perk': {'plugin': PROPHECY, 'id': prophecy_perk(name), 'name': name}, 'lights': lights, 'powers': list(powers)}
                           for name, lights, powers in zip(STAGES[prefix], STAGE_LIGHTS, STAGE_POWERS)]
    # 2026-12-11 (curator: a fresh character two-shot a spider and a bandit; "make the damage scale with Elementalism, very weak
    # early on and the default at 100 ... 1-25, 26-50, 51-75, 76-100, 4 different damage values"): the DLL (1.32.0) casts every
    # staff spell at this effectiveness (hostile effects only: summons and the cloak's own buff keep their numbers; a hazard's
    # or cloak aura's damage is cast by the hazard / cloak itself and is not scaled). (Elementalism up to, effectiveness)
    return json.dumps({'casts': casts, 'stages': stages, 'scale': {'skill': 'Elementalism (Destruction)', **ELEMENTALISM_CURVE}}, indent=2) + '\n'


def enable(t, profile):
    if mo2_running():
        raise SystemExit('Mod Organizer is running: close it first (it rewrites the profile files on exit)')
    path = os.path.join(t['modlistRoot'], 'profiles', profile, 'modlist.txt')
    raw = open(path, 'rb').read().decode('utf-8')
    nl = '\r\n' if '\r\n' in raw else '\n'
    lines = raw.split(nl)
    anchor = '+Zenderal - Stance Overlays'
    assert anchor in lines, anchor
    # modlist.txt: first line = highest priority. The overlay above its two sources, all three right above the
    # Stance Overlays (so above FHR, OAR and every animation mod they overlay)
    # wanted, top to bottom (= highest priority first): overlay, moveset, staff, then the anchor
    want = [OVERLAY_MOD, SOURCE_MOD]                  # STAFF_MOD (Shepiao's) is no longer used: unticked below
    for mod in want:
        for mark in ('+', '-'):
            if mark + mod in lines:
                lines.remove(mark + mod)
    if '+' + STAFF_MOD in lines:
        lines[lines.index('+' + STAFF_MOD)] = '-' + STAFF_MOD
    at = lines.index(anchor)
    lines[at:at] = ['+' + m for m in want]
    changed = True
    print(f'{profile}/modlist.txt: {" > ".join(want)} > {anchor[1:]}')
    open(path, 'wb').write(nl.join(lines).encode('utf-8'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--enable', action='store_true')
    ap.add_argument('--profile', default='Ultra')
    a = ap.parse_args()
    t = tools()
    mods = t['modsDir']
    src = os.path.join(mods, SOURCE_MOD, *OAR_REL.split('/'))
    assert os.path.isdir(src), src
    assert os.path.isfile(os.path.join(mods, 'Pretty Enderal Armory', 'meshes', 'enderal', 'weapons', 'staves', 'staffoficespikes3rd.nif')), 'Pretty staff mesh'
    out_mod = os.path.join(mods, OVERLAY_MOD)
    written = 0
    for folder in ALL_FOLDERS:
        fdir = os.path.join(src, folder)
        cfg = json.load(open(os.path.join(fdir, 'config.json'), encoding='utf-8-sig'))
        assert cfg['priority'] == int(folder), folder
        assert not os.path.exists(os.path.join(fdir, 'user.json')), f'{fdir} already has a user.json'
        tags = folder_tags(fdir)
        if folder in FOLDERS:
            prefix, value = FOLDERS[folder]
            assert all(re.fullmatch(rf'\$DAS(?:{prefix}\d+|d)', x) for x in tags), (folder, sorted(tags))
            live = prefix in ELEMENTS
            if live:
                need = {x for x in tags if x not in UNMAPPED}
                missing = {x for x in need if x[4:] not in SPELLS}
                assert not missing, f'{folder}: tags without a spell: {sorted(missing)}'
            if live and prefix == 's':
                # 2026-12-11 (curator): the effigies (Shatterveil's decoy base) wield storm-attuned bladestaffs: the storm
                # folder also plays for them (no talent of their own; the Rage DLL 1.36.0 casts their payloads)
                conds = [cond_keyword(), cond_attunement(value),
                         {'condition': 'OR', 'requiredVersion': '1.0.0.0', 'Conditions': [
                             {'condition': 'AND', 'requiredVersion': '1.0.0.0', 'Conditions': [cond_player(), cond_perk(value)]},
                             cond_effigy(), cond_effigy_faction()]}]   # 2026-12-11 12:45: the decoys played FHR's NPC attack 1, so IsActorBase did not match them (Shatterveil clones the base?); their faction too
            else:
                conds = [cond_keyword(), cond_player(), cond_perk(value), cond_attunement(value)] if live else [NEVER]
        else:
            live, conds = False, [NEVER]
        user = {'name': cfg.get('name', folder), 'description': 'Zenderal - Sorcery Bladestaff overlay (01-build-overlay.py)',
                'priority': cfg['priority'], 'disabled': not live, 'conditions': conds}
        if cfg.get('overrideAnimationsFolder'):
            user['overrideAnimationsFolder'] = cfg['overrideAnimationsFolder']
        # 2026-12-11 (curator: without Misty Step "it's just the standard dodge we use"): every element folder carries the
        # moveset's own step dodges (TkDodge\StepDodge*.hkx) and forward roll, which OAR played over the list's rolls whenever
        # the staff was attuned, talent or not. Disabled per animation (OAR's replacementAnimDatas, both projects): the
        # list's dodge plays without the talent; with Misty Step the clips play again from DODGE_FOLDER (write_dodge_submod)
        dodge_clips = []
        for rel in DODGE_CLIPS:
            if os.path.isfile(os.path.join(fdir, *rel.split('/'))):
                dodge_clips.append(rel)
        if dodge_clips:
            user['replacementAnimDatas'] = [
                {'projectName': proj, 'path': 'data\\' + '\\'.join(OAR_REL.split('/') + [folder] + rel.split('/')), 'disabled': True}
                for proj in ('DefaultMale', 'DefaultFemale') for rel in dodge_clips]
        out = os.path.join(out_mod, *OAR_REL.split('/'), folder, 'user.json')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'w', encoding='utf-8', newline='\n') as fh:
            json.dump(user, fh, indent=1)
        written += 1
        print(f'  {folder}: {"live, attunement %d" % FOLDERS[folder][1] if live else "disabled"}')
    copied = write_dodge_submod(src, out_mod)
    print(f'  {DODGE_FOLDER}: Misty Step dodge submod, {copied} clips')
    ini = os.path.join(out_mod, *INI_REL.split('/'))
    os.makedirs(os.path.dirname(ini), exist_ok=True)
    with open(ini, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(build_ini())
    write_shatterveil_ini(t)
    dll_json = os.path.join(out_mod, *DLL_JSON_REL.split('/'))
    os.makedirs(os.path.dirname(dll_json), exist_ok=True)
    with open(dll_json, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(build_dll_json())
    with open(os.path.join(out_mod, 'meta.ini'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('[General]\nmodid=0\nversion=1.0.0\nnewestVersion=\ncategory=0\ninstallationFile=\n'
                 'comments=Generated by src/SorceryBladestaff/tools/01-build-overlay.py; nothing here is hand-edited.\n')
    print(f'{written} user.json + {INI_REL} + {DLL_JSON_REL} ({len(DLL_CAST)} right-hand casts) -> {out_mod}')
    if a.enable:
        enable(t, a.profile)


if __name__ == '__main__':
    main()
