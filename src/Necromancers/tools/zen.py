"""Zen, First of the Unsent: the faction's boss (curator 2026-12-04: "a special boss battle, voiced by me and
rewarding an armor set and Relentless sword (Zen version, 1 handed)").

The fight (ZNC_ZenScript; curator's stages, 2026-12-04):
  1  melee with buffs, absorbs most magic (70%, not immune), highly mobile, lots of dashing;
  2  ranged magic (Dark Hierophant, Kittytail's Ghostlight.esl, read by GetFormFromFile: no master) and 3 undead every
     10 s;
  3  melee with Echoes (clones) of himself, ruptures of the ground round the player;
  4  all of it, 3 undead every 5 s.
At 25% Health (or a bleedout: he is essential until the last stage) he returns to his circle, heals and changes his
fight; three times. Every stage is "hyper aggressive" (the Fog Wood Lightborn's relentless combat style) and dashes
like the Lightborn (their rush: restrained TranslateTo, then MoveTo beside the target, a stagger, a power attack).

Records 0xE10-0xE7F (build(); his music 0xE70-0xE79, MUSIC); his site is 02-plan-camps.py's (zen.json), its refs 03-build-camps.py's (0xF00-).
Face: the donor's face data (FACE_DONOR) on his own record, so he keeps his OWN voice type (a Traits template would
lend the template's voice); his head mesh and face tint are copies of the donor's, by 06-zen-face.py. His Echoes take
him as their Traits template (his face, his facegen). The voice sheet is dialogue/zen-lines.csv, written here; the
recordings install with 07-install-zen-voice.py.

His look is the curator's reference (2026-12-04): Ebonwraith's Lord plate, gauntlets and greaves under the thorn
crown, bare-headed, red eyes (06-zen-face.py). The reward armor set is still a placeholder.

2026-12-05 (curator, after the first fights in the Sanctum): no purple glow on him (ZNC_ZenShader is no longer played on
him or his Echoes; the record stays so a save's running copy can be stopped), 10% taller than a normal person (HEIGHT,
his Echoes too), stage 1 sword and shield (the Warden's Shield SHIELD_KEY rides in his inventory, not his outfit: the
script equips it in stage 1 and keeps it off afterwards; stage 1's style blocks now and then, STYLE_OVERRIDES).
"""
import csv
import glob
import os
import re

from common import PLUGIN, REF, ROOT, name_block, num, read, refs, set_top, top_block, write
from build_npcs import DROP_SCRIPT, PLACED_REFS, strip_script

S = 'Skyrim.esm'
F = 'Enderal - Forgotten Stories.esm'
RS_PLUGIN = 'Zenderal - Relentless Sword.esp'
SWORD = '00082A:' + RS_PLUGIN                  # JS_RelentlessSwordZen (src/RelentlessSwordPatreon): his blade, the reward
SWORD_YAML = os.path.join(ROOT, '..', '..', 'RelentlessSwordPatreon', 'RelentlessSwordPatreonESP', 'Weapons',
                          'JS_RelentlessSwordZen - 00082A_Zenderal - Relentless Sword.esp.yaml')
FACE_DONOR = '_00E_Silberhain_GuardDummy'      # 0966B6: dark hair to the shoulders, short full beard (curator's
FACE_DONOR_ID = 0x0966B6                        # reference 2026-12-04; EGO's record wins, face unchanged)
EP_SCRIPT = '''VirtualMachineAdapter:
  Scripts:
  - Name: _00E_EPOnDeath
    Properties:
    - MutagenObjectType: ScriptObjectProperty
      Name: BlameSpellKeyword
      Object: 05BD16:Skyrim.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: EPFaction
      Object: 039DCE:Skyrim.esm
    - MutagenObjectType: ScriptObjectProperty
      Name: PlayerRef
      Object: 000014:Skyrim.esm
    - MutagenObjectType: ScriptIntProperty
      Name: RewardExp
      Data: 0
'''                                             # Enderal's EP reward, as _26E_Magier00_Aggressive carries it
REF21 = os.path.join(REF, 'base-2.1.4.4', 'Skyrim')

# ---- FormIDs (keep in step with ZNC_ZenScript.psc / ZNC_ZenEchoScript.psc: check_script() asserts it)
ID_ZEN = 0xE10
ID_ECHO = 0xE11
ID_VOICE = 0xE12
ID_STYLE0 = 0xE13                              # + stage - 1 (0xE13-0xE16)
ID_MECHANIC = 0xE17                            # KYWD: our own mechanic spells, exempt from the spell temper
ID_TEMPER = 0xE18                              # PERK: his spells at the player land at SPELL_TEMPER
ID_RUSH_MGEF = 0xE19
ID_RUSH_SPEL = 0xE1A
ID_SHADER = 0xE1B                              # EFSH: his dark aura (stages 1 and 4) and the shifts
ID_SUMMONS = 0xE1C                             # FLST: the undead he raises (roster.ZEN_UNDEAD: tier-4 dead, mages, archers)
ID_SAYGATE = 0xE1D                             # GLOB: opens one scripted line at a time
ID_DEFEATED = 0xE1E                            # GLOB: 1 once he is dead
ID_QUEST = 0xE1F                               # QUST: his lines (start game enabled)
ID_OUTFIT = 0xE20
ID_ECHO_BLADE = 0xE21                          # WEAP: the Echoes' non-playable copy of Relentless Zen
ID_HUB_LINK = 0xE22                            # KYWD: Zen's linked ref to his circle's centre marker
ID_RACE = 0xE23                                # RACE: his race's knockdown-immune copy (race_copy)
ID_BARK_READY = 0xE24                          # GLOB: 1 = a combat line may be said (ZNC_ZenScript.BarkTick / CombatBark)
ID_BARK_LAST = 0xE25                           # GLOB: the last combat line said (its BARK_SCRIPT Line)
BARK_SCRIPT = 'ZNC_ZenBarkInfo'                # the combat INFOs' Begin fragment: tells his script a line began
BARK_KEYS = ('attack', 'power', 'hit')         # the engine's combat topics (curator 2026-12-05: "Is that all the Cycle
#                                                gave you?" six times seconds apart): a shared gap, never the same twice
ID_TOPIC0 = 0xE28                             # DIAL: one per TOPICS entry (0xE28-0xE3C)
ID_NOSTAGGER_PERK = 0xE3D                     # PERK: Mod Incoming Stagger x0 (no Chocolate Poise break; 2026-12-08)
ID_NOSTAGGER_MGEF = 0xE3E                     # MGEF: carries Prophecy's ZP_StaggerLockout, which its Stagger effects
ID_NOSTAGGER_SPEL = 0xE3F                     #   and EGO's XionStagger refuse; SPEL: the ability holding it
LOCKOUT_KW = '000B4C:Zenderal - Prophecy.esp'  # ZP_StaggerLockout (Fog Wood's Lightborn carry the same pair)
ID_INFO0 = 0xE40                               # INFO: one per LINES entry (0xE40-ID_LAST)
ID_LAST = 0xE6F
ID_MUSIC0 = 0xE70                              # MUSC: one per MUSIC entry (0xE70-0xE74)
ID_MUSIC_TRACK0 = 0xE75                        # MUST: its track (0xE75-0xE79)
# stage 2's motes (curator 2026-12-05): ZNC_ZenScript's ID_MOTE_* / ID_WARD_* / ID_NIGHT_* (motes())
ID_MOTE_WHITE = 0xE90                          # MSTT: a mote of light over each fire bowl (Magelight's ball)
ID_MOTE_BLACK = 0xE91                          # MSTT: the mote of night (a black sun: 10-build-night-mote.py)
ID_MOTE_WHITE_LIGHT = 0xE92                    # LIGH
ID_MOTE_BLACK_LIGHT = 0xE93                    # LIGH
ID_WARD_MGEF = 0xE94                           # the Second's ward: its art (Penance Aura's swords) set by SKSE
ID_WARD_SPEL = 0xE95                           # ability
ID_NIGHT_MGEF = 0xE96                          # the player's buff once the mote of night is touched
ID_NIGHT_SPEL = 0xE97                          # ability
ID_NIGHT_ACTI = 0xE98                          # ACTI: the mote of night the player touches (activate key; 2026-12-06)
ID_LIGHT_KYWD = 0xE99                          # KYWD: Ghostlight's light damage, given by his script (AddKeywordToForm):
#                                                his temper perk takes it off him and his Echoes (stage 3's storms hurt him)
NIGHT_SCRIPT = 'ZNC_NightMoteScript'           # the touch: tells ZNC_ZenScript.MoteTouched
ID_FINAL_SNDR = 0xE9A                          # SNDR: his last words as a plain sound (final_sound_records)
ID_FINAL_SOUND = 0xE9B                         # SOUN: ZNC_ZenScript.Defeat plays it when the dialogue line is unvoiced
# 0xE9C-0xE9E: his death's three explosions, retired 2026-12-07 night (never reuse): seen in game as purple and
# blue boxes (death_burst says why). The burst is now the fight's own motes, flying out (ZNC_ZenScript.MoteBurst).
# 0xE9F (LIGH, his death's white flash) and 0xEB0 (EXPL, Shatter Soul redrawn in white), retired 2026-12-07 (never
# reuse): the 23:04 test saw the room light up white, no explosion. The explosion is Arcane Cross's (death_burst).
ID_CROSS_BURST = 0x84A                         # Ghostlight's _BL_ExpFlare: Arcane Cross's (Grand Cross 0x86C) explosion
CROSS_BURST_YAML = os.path.join(REF, 'mods', 'DarkHierophantMagic', 'Explosions', '_BL_ExpFlare - 00084A_Ghostlight.esl.yaml')
FINAL_SOUND_FILE = 'data\\sound\\fx\\Zenderal\\Necromancers\\ZenFinal.wav'   # = 07-install-zen-voice.py FINAL_SOUND
VOICE_CATEGORY = '0876BD:' + S                 # AudioCategoryVOCGeneral: the voice slider
VOICE_OUTPUT = '10F216:' + S                   # SOMDialogue3D4000: a voice at the speaker
# his light storms hit harder in stages 3 and 4 (curator 2026-12-07: "make the stage 3 and 4 clones and AOE magic do
# more damage"): ZNC_ZenScript.LightPower sets the storm spell's Health damage to LIGHT_HEALTH_BASE x LIGHT_MULT while his
# fight lasts (SKSE, not saved) and back after; check_light asserts the script's base against Kittytail's record
LIGHT_SPELL_YAML = os.path.join(REF, 'mods', 'DarkHierophantMagic', 'Spells',
                                '_BL_OppressiveBarrierHazardDamage - 00081F_Ghostlight.esl.yaml')
LIGHT_HEALTH_MGEF = '000806:Ghostlight.esl'      # _BL_HazardDamageMGEF: Health, its first effect
# His own light never lands on him or his Echoes (curator 2026-12-06; again after the 2026-12-07 18:35 test: "The AOE on
# stage 3 and 4 still damage Zen, he needs to be immune to it"). The temper perk's Mod Incoming Spell Magnitude x0 on the
# PO3 keyword (ID_LIGHT_KYWD) did nothing in that test although the log showed all four effects carrying it: the storm
# still struck him, and killed his Echoes (two "fell to None"). So Kittytail's attack spells he, his storm and his AI use
# are overridden here, verbatim but for one condition on every effect: the target lacks his temper perk (only he and his
# Echoes carry it). Effect conditions are checked each time an effect lands. This plugin masters Ghostlight.esl for it.
OWN_LIGHT_SPELLS = ['00081F', '00086B', '000869', '00086A']   # the storm's hit, Retribution, Penance, Absolution
GHOSTLIGHT_SPELLS = os.path.join(REF, 'mods', 'DarkHierophantMagic', 'Spells')
# The night mote was the Boethiah shrine's orb until the 17:48 test: an additive glow in a blue palette, so it read as
# one more white mote (curator: "all the motes were the same color"); then Enderal's Black Stone until the 18:09 test
# ("just a black colored crystal, it needs to be a black mote of light"). Now the white motes' own mesh made a black
# sun: a black core in a violet corona (10-build-night-mote.py writes it into the MO2 mod, not committed).
MOTE_MODELS = {'white': 'Magic\\LightSpellProjectile.nif',
               'black': 'Zenderal\\Necromancers\\NightMote.nif'}
MOTE_BOUNDS = {'white': ((-16, -16, -16), (16, 16, 16)), 'black': ((-22, -22, -22), (22, 22, 22))}
# the mote of night's pick sphere (10-build-night-mote.py PICK_RADIUS): the crosshair finds an activator only
# through collision, so the black sun carries a layer-15 sphere the player walks through
HALL_BOWL = '109802:' + S                      # WinterholdPit01: the eight fire bowls ZNC_ZenScript.MoteSpot names
HALL_HUB = '000828:Zenderal - Necromancers Hall.esp'   # his hub marker (08-build-hall.py ID['hub'])

ZEN_LEVEL = 100                                # curator 2026-12-05 (was 60); his Echoes share it
ZEN_HEALTH = 3600                              # HealthOffset, which never reaches the game (18:26 test: full 1855); his real
#                                                maximum is set by ZNC_ZenScript.FullHealth (ZEN_MAX 2710). Each of his four stages;
ZEN_BASE_HEALTH = 1000                         # 1800 + 500 doubled (curator 2026-12-07: "double Zens current health")
ZEN_MAGICKA, ZEN_STAMINA = 900, 600
ZEN_EP = 1500                                  # _00E_EPOnDeath RewardExp (the Seconds pay 400)
ATTACK_CHANCE = 50                             # % of his Attack barks that are said (curator 2026-12-05: "a little
#                                                less frequent"; a failed roll is silence: his voice type has no other)
ECHO_HEALTH = 100                              # HealthOffset; 300 + 300 halved (curator 2026-12-07: "give the clones
ECHO_BASE_HEALTH = 200                         # lower health"; a slain Echo heals him 25%)
IMMUNE_PARALYSIS = '0F23C5:' + S               # ImmuneParalysis / ImmuneStrongUnrelentingForce: every paralysis in the
IMMUNE_GRAB = '0172AC:' + S                    # list but 2 asks HasKeyword == 0, Malviser's Gauntlet's grab the other
#                                                (curator 2026-12-07: "make it so Zen can't be disarmed or immobilized";
#                                                the rest is his script's: ShakeOff, Rearm, KeepSpeed)
BOSS_KYWD = '090CA9:' + S                      # ActorTypeBoss: Enemy Threat's boss rules + TrueHUD's bar (ini below)
TYPE_HUMANOID = '03C700:' + S
GHOST_ABILITY = '0D2056:' + S                  # GhostAbilityNew: the Echoes are see-through
PACKAGE = '09361E:' + S                        # _DefaultSandboxEditorLocation256: he waits inside his circle
CLASS = '013176:' + S                          # CombatWarrior1H
SPELL_TEMPER_TOTAL = 0.25                      # Dark Hierophant at full strength one-shots (the Lightborn's lesson)
BOSS_DEALT = 1.3                               # Enemy Threat's boss bonus on top
SPELL_TEMPER = round(SPELL_TEMPER_TOTAL / BOSS_DEALT, 3)
RUSH_STAGGER = 0.5
# knockdown immunity (curator 2026-12-04, "also make Zen knockdown immune"): his race's WINNING record (first hit here,
# last-loading first: EGO's DS Unique Races 279 > EGO 62 > base 2.1.4.4) copied as the Fog Wood Lightborn's are
# (src/FogWood/tools/07 race_copy): not Playable, + the engine's NoKnockdowns, ArmorRace = DefaultRace (every one of his
# addons and the vanilla body names it first). His Echoes take it with his Traits.
RACE_WINNERS = [os.path.join(REF, 'mods', 'EGODSRaces', 'Races'),
                os.path.join(REF, 'mods', 'EGO - Enderal Gameplay Overhaul', 'Races'),
                os.path.join(REF21, 'Races')]
DEFAULT_RACE = '000019:' + S
MENU_OBJECT = '0435A5:' + S
EQUIP_BOTH = '013F44:' + S
GOLD = '00000F:' + S

# the stages' combat styles: (source, melee, magic, ranged, staff, relentless)
STYLE_SRC = {'csHumanBoss1H': '03DECE', 'csSpellsword': '107812'}
STYLES = [('csHumanBoss1H', 10.0, 0.2, 0.5, 0.5, True),     # 1: the blade
          ('csSpellsword', 0.2, 10.0, 1.0, 1.0, False),     # 2: magic at range: the source keeps its distance rules
          ('csHumanBoss1H', 10.0, 0.2, 0.5, 0.5, True),     # 3: the blade, with his Echoes
          ('csSpellsword', 3.0, 1.5, 1.0, 1.0, True)]       # 4: both
RELENTLESS = {'OffensiveMult': 1.0, 'DefensiveMult': 0.15, 'GroupOffensiveMult': 1.0, 'AvoidThreatChance': 0.0,
              'SpecialAttackMult': 1.0, 'CircleMult': 0.0, 'FallbackMult': 0.0, 'FlankDistance': 0.1,
              'StalkTime': 0.0, 'LongRangeStrafeMult': 0.1}

# what he wears (gear.py keys), the curator's reference (2026-12-04): Ebonwraith's Lord plate with its cowl and cape,
# gauntlets, plated greaves, the thorn crown on his bare head (the crowned helmet stays the Seconds')
ZEN_OUTFIT = ['DKPlate', 'DKGauntlets', 'DKGreaves', 'LordCrown']
SHIELD_KEY = 'DKShield'                        # the Warden's Shield: stage 1 (curator 2026-12-05)
HEIGHT = 1.1                                   # curator 2026-12-05: "10% larger than a normal person"
# per-stage changes on top of STYLES/RELENTLESS: stage 1 holds a shield, so it blocks now and then (RELENTLESS's 0.15
# made a shield decoration)
STYLE_OVERRIDES = {1: {'DefensiveMult': 0.35}}
SECOND_KEYS = ('ZNC_LordT4_1', 'ZNC_LordT4_2')  # the Seconds his stage 2 calls (ZNC_ZenScript ID_SECOND0, + 1)

LINE_SCRIPT = 'ZNC_ZenLineInfo'                # the scripted lines' Begin/End fragment: his defeat waits for his last words
# ---- the Set of the First (curator 2026-12-05: "his crown still says "Crown of the second" ... it should be First";
# "we should give the armor set a special unique bonus set effect / enchantment"). His four pieces as their own records
# (the Wardens and the Seconds keep theirs), each enchanted, on Enderal's set mechanism as the Pathless Hand's set: every
# piece runs _00E_ArmorSetScript (2.1's ArmorSetListener version, the Tracker cuirass's VMAD), which counts the pieces
# worn into ID_SET_COUNT and holds bonus spell i while i + 2 are worn. Effects: base Enderal's constant-self enchantment
# effects (EGO's records where it overrides them). Block 0xEA0-0xEAF (0xEB0 retired: his death's white burst for one
# build, 2026-12-07; 0xEB1-0xEBF free).
ID_SET_ARMO0 = 0xEA0                           # ARMO x4, FIRST_SET order
ID_SET_ENCH0 = 0xEA4                           # ENCH x4
ID_SET_BONUS0 = 0xEA8                          # SPEL x3: held while 2, 3, 4 pieces are worn
ID_SET_LIST = 0xEAB                            # FLST: the pieces
ID_SET_BONUS_LIST = 0xEAC                      # FLST: the bonus spells
ID_SET_COUNT = 0xEAD                           # GLOB: pieces worn
ID_SET_DEAD_MGEF = 0xEAE                       # MGEF: The Dead Remember (SET_SCRIPT)
ID_SET_RAISE = 0xEAF                           # SPEL: the reanimation it casts on the slain
SET_NAME = 'Set of the First'
SET_SCRIPT = 'ZNC_FirstSetDeadEffect'
SET_SRC_ARMOR = '_25E_LSet_PathfindersCuirass - 0508C6_Skyrim.esm.yaml'
SET_SRC_ENCH = '_03E_25_LSet_PathfindersCuirass_Ench - 13F4E9_Skyrim.esm.yaml'
SET_SRC_BONUS = '_25E_LSet_2Pieces - 13F4EE_Skyrim.esm.yaml'
SET_SRC_IDS = ('13F4ED:Skyrim.esm', '13F4EC:Skyrim.esm', '046E07:Skyrim.esm')   # the Tracker's bonus list, global, set list
RAISE_SRC = 'ReanimateCorpseRightHand - 10105F_Skyrim.esm.yaml'   # Enderal's reanimate corpse: target actor, 60 s
RAISE_LEVEL = 100                              # its magnitude: the highest level it raises (the record's 20)
FORT_HEALTH, FORT_MANA, FORT_STAMINA, STAMINA_RATE, FORT_ONEHANDED, FORT_BLOCK, FORT_ENTROPY, RESIST_MAGIC, ARMOR = (
    x + ':' + S for x in ('0493AA', '049504', '049507', '07A105', '07A0FF', '07A0F3', '07A0F5', '0B7A35', '0CAB90'))
LOW_HEALTH = 0.34                              # the Ward of the First: below a third of the player's Health
FIRST_SET = [  # (gear key it copies (ZEN_OUTFIT order), EditorID suffix, name, value, enchantment [(effect, magnitude)])
    ('DKPlate', 'Plate', 'Plate of the First', 1400, [(FORT_HEALTH, 30), (RESIST_MAGIC, 10)]),
    ('DKGauntlets', 'Gauntlets', 'Gauntlets of the First', 600, [(FORT_ONEHANDED, 10), (FORT_BLOCK, 10)]),
    ('DKGreaves', 'Greaves', 'Greaves of the First', 600, [(FORT_STAMINA, 30), (STAMINA_RATE, 15)]),
    ('LordCrown', 'Crown', 'Crown of the First', 1500, [(FORT_MANA, 30), (FORT_ENTROPY, 10)]),
]
SET_BONUS = [  # held while 2, 3, 4 pieces are worn: (description, [(effect, magnitude, below LOW_HEALTH only)])
    ('Increases Entropy by <15> points.', [(FORT_ENTROPY, 15, False)]),
    ('Increases Health by <50> points and magic resistance by <15>%.',
     [(FORT_HEALTH, 50, False), (RESIST_MAGIC, 15, False)]),
    ('The dead remember: an enemy you slay rises and fights for you for 60 seconds. Below a third of your Health, '
     'the Ward of the First: armor rating +<150> and magic resistance +<25>%.',
     [('dead', 0, False), (ARMOR, 150, True), (RESIST_MAGIC, 25, True)]),
]

# ---- dialogue: topics (key, EditorID, category, subtype, subtype name, gate) and lines
TOPICS = [('intro', 'ZNC_ZenIntro', 'Misc', 'Idle', 'IDLE', 1),
          ('stage2', 'ZNC_ZenStage2', 'Misc', 'Idle', 'IDLE', 2),
          ('stage3', 'ZNC_ZenStage3', 'Misc', 'Idle', 'IDLE', 3),
          ('stage4', 'ZNC_ZenStage4', 'Misc', 'Idle', 'IDLE', 4),
          ('final', 'ZNC_ZenFinal', 'Misc', 'Idle', 'IDLE', 5),
          ('dash', 'ZNC_ZenDash', 'Misc', 'Idle', 'IDLE', 6),
          ('summon', 'ZNC_ZenSummon', 'Misc', 'Idle', 'IDLE', 7),
          ('echoes', 'ZNC_ZenEchoes', 'Misc', 'Idle', 'IDLE', 8),
          ('rupture', 'ZNC_ZenRupture', 'Misc', 'Idle', 'IDLE', 9),
          ('return', 'ZNC_ZenReturn', 'Misc', 'Idle', 'IDLE', 10),
          ('attack', 'ZNC_ZenAttack', 'Combat', 'Attack', 'ATCK', None),
          ('power', 'ZNC_ZenPowerAttack', 'Combat', 'PowerAttack', 'POAT', None),
          ('hit', 'ZNC_ZenHit', 'Combat', 'Hit', 'HIT_', None),
          ('ward', 'ZNC_ZenWard', 'Misc', 'Idle', 'IDLE', 14),
          ('second', 'ZNC_ZenSecond', 'Misc', 'Idle', 'IDLE', 15)]
# (recording / INFO EditorID suffix, topic key, text, direction). The texts are drafts for the curator to change
# before recording: the lip sync is generated from the record's text, so rerun 01 before 07 after any change.
LINES = [
    ('Intro_1', 'intro', "So the Cycle sends another. I was like you, once. Chosen. Certain. Used. "
                         "Come, then. Let me show you what waits at the end of the road.",
     'calm, weary, almost kind; he has waited here a long time', 'the player first comes near his circle'),
    ('Return_1', 'return', "Back again? Then we begin again. We always do.",
     'dry, unsurprised', 'the player returns after leaving mid-fight'),
    ('Stage2_1', 'stage2', "Enough steel. My Seconds will answer for me, warded in blades of light. "
                           "Only the dark among the lights can break it. Find it, if you can.",
     'cold, unhurried; he vanishes as he speaks',
     'first time at a quarter of his Health: he vanishes in black smoke, rises out of the ground and floats over his '
     'circle; eight motes over the fire bowls, seven of light and one black stone'),
    ('Stage3_1', 'stage3', "Every one of them was you. Every one of them was me. Face us all.",
     'many voices in one; quiet, then hard', 'the fourth Second falls: he vanishes and rises out of the ground with two Echoes'),
    ('Stage4_1', 'stage4', "Then let it end the way it always ends. In fire, in the dark, with the dead looking on.",
     'furious, no restraint left', 'third time at a quarter of his Health: he vanishes and rises again, three Echoes'),
    ('Final_1', 'final', "When the Keepers smile at you... remember me. I was the First. You will not be the last.",
     'dying, on his knees; bitter, then almost pitying', 'beaten in the last stage'),
    ('Dash_1', 'dash', 'Too slow.', 'a breath at your ear', 'a dash (a few in three)'),
    ('Dash_2', 'dash', 'Here.', 'close, mocking', 'a dash'),
    ('Dash_3', 'dash', 'Behind you.', 'whisper', 'a dash'),
    ('Summon_1', 'summon', 'Rise, brothers. One more time.', 'commanding, tired', 'raising his dead'),
    ('Summon_2', 'summon', 'The dead remember. Stand.', 'low, certain', 'raising his dead'),
    ('Echoes_1', 'echoes', 'Which of us will you kill?', 'amused', 'his Echoes appear'),
    ('Echoes_2', 'echoes', 'We are the Unsent. We are many.', 'many voices in one', 'his Echoes appear'),
    ('Rupture_1', 'rupture', 'Stand in the light they gave you.', 'hissed', 'light storms fall round the player'),
    ('Rupture_2', 'rupture', 'Burn.', 'flat', 'light storms fall round the player'),
    ('Attack_1', 'attack', 'Fall.', 'effort', 'combat: an attack (the game picks)'),
    ('Attack_2', 'attack', 'Kneel.', 'effort', 'combat: an attack'),
    ('Attack_3', 'attack', 'Again.', 'effort', 'combat: an attack'),
    ('Power_1', 'power', 'Break!', 'a shout', 'combat: a power attack'),
    ('Power_2', 'power', 'For the Unsent!', 'a shout', 'combat: a power attack'),
    ('Hit_1', 'hit', 'Is that all the Cycle gave you?', 'contempt', 'combat: he is hit'),
    ('Hit_2', 'hit', 'Pain is an old friend.', 'a hiss through teeth', 'combat: he is hit'),
    ('Ward_1', 'ward', 'You found it. The dark among the lights. So did I, once.',
     'quiet, almost proud', 'stage 2: the player touches the mote of night and the ward of blades breaks'),
    ('Ward_2', 'ward', 'Clever. The Keepers never taught you that.', 'dry, bitter',
     'stage 2: the ward of blades breaks'),
    ('Second_1', 'second', 'Another of mine. Every one of them followed me here.', 'grief held down',
     'stage 2: a Second of the Unsent falls (the dark mote moves to another fire bowl)'),
    ('Second_2', 'second', 'Count them as they fall. I count them every night.', 'low, hollow',
     'stage 2: a Second of the Unsent falls'),
]
SHEET = os.path.normpath(os.path.join(ROOT, '..', 'dialogue', 'zen-lines.csv'))
# His boss music (curator 2026-12-05: "Stage 1 is the build up Stage 2 gets intense Stage 3 build up again Stage 4
# Intense"): Synthezx's "Broken Spirit" cut into loops by 09-install-zen-music.py (its SECTIONS; the audio is the
# curator's licence, not committed). One music type per stage, each cycling its one track, cutting in abruptly as
# Enderal's arena and Bone Hunter types do; the priority rises with the stage (a lower number wins), so the next
# stage's type takes over the moment ZNC_ZenScript.Music adds it. The finale plays once as he falls.
MUSIC_PATH = 'data\\music\\Zenderal\\Necromancers\\'
MUSIC = [                                      # (MUSC EditorID, MUST EditorID = file name, priority, fade, flags)
    ('ZNC_ZenMusic1', 'ZNC_ZenStage1', 22, 2, ('AbruptTransition', 'CycleTracks')),
    ('ZNC_ZenMusic2', 'ZNC_ZenStage2', 21, 2, ('AbruptTransition', 'CycleTracks')),
    ('ZNC_ZenMusic3', 'ZNC_ZenStage3', 20, 2, ('AbruptTransition', 'CycleTracks')),
    ('ZNC_ZenMusic4', 'ZNC_ZenStage4', 19, 2, ('AbruptTransition', 'CycleTracks')),
    ('ZNC_ZenMusicFinale', 'ZNC_ZenFinale', 18, 1, ('PlaysOneSelection', 'AbruptTransition')),
]


def fk(local):
    return f'{local:06X}:{PLUGIN}'


def q(text):
    return "'" + text.replace("'", "''") + "'"


def info_edid(suffix):
    return 'ZNC_Zen_' + suffix


def combat_style(local, edid, src, scores, relentless, overrides=None):
    path = glob.glob(os.path.join(REF21, 'CombatStyles', f'{src} - {STYLE_SRC[src]}_Skyrim.esm.yaml'))[0]
    s = read(path)
    s = re.sub(r'^FormKey: .*$', 'FormKey: ' + fk(local), s, count=1, flags=re.M)
    s = re.sub(r'^EditorID: .*$', 'EditorID: ' + edid, s, count=1, flags=re.M)
    for kind, value in zip(('Melee', 'Magic', 'Ranged', 'Staff'), scores):
        s, k = re.subn(rf'^EquipmentScoreMult{kind}: .*$', f'EquipmentScoreMult{kind}: {value}', s, flags=re.M)
        assert k == 1, (edid, kind)
    if relentless:
        for field, value in RELENTLESS.items():
            s, k = re.subn(rf'^(\s*){field}: .*$', lambda m: f'{m.group(1)}{field}: {value}', s, flags=re.M)
            assert k == 1, (edid, field)
    for field, value in (overrides or {}).items():
        s, k = re.subn(rf'^(\s*){field}: .*$', lambda m: f'{m.group(1)}{field}: {value}', s, flags=re.M)
        assert k == 1, (edid, field)
    s = re.sub(r'^Flags:\n- Dueling\n', 'Flags: []\n', s, flags=re.M)     # never circle in a duel
    assert 'Dueling' not in s, edid
    return write('CombatStyles', edid, local, s)


def mgef_shock():
    lines = ['FormKey: ' + fk(ID_RUSH_MGEF), 'EditorID: ZNC_ZenRushShock', 'Name:', '  TargetLanguage: English',
             "  Value: 'Unsent Stride'", 'MenuDisplayObject: ' + MENU_OBJECT, 'Flags:', '- Hostile', '- HideInUI',
             '- PowerAffectsMagnitude', 'Archetype:', '  MutagenObjectType: MagicEffectArchetype', '  Type: Stagger',
             'CastType: FireAndForget', 'TargetType: TargetActor', 'Keywords:', '- ' + fk(ID_MECHANIC),
             'SkillUsageMultiplier: 1', 'DualCastScale: 1', 'CastingSoundLevel: Silent', 'Sounds: []', 'Description:',
             '  TargetLanguage: English', "  Value: 'Zen crosses the ground in a breath and lands beside you: you reel.'"]
    write('MagicEffects', 'ZNC_ZenRushShock', ID_RUSH_MGEF, '\n'.join(lines))
    lines = ['FormKey: ' + fk(ID_RUSH_SPEL), 'EditorID: ZNC_ZenRushShock', 'Name:', '  TargetLanguage: English',
             "  Value: 'Unsent Stride'", 'MenuDisplayObject: ' + MENU_OBJECT, 'EquipmentType: ' + EQUIP_BOTH,
             'Description:', '  TargetLanguage: English', "  Value: 'Zen lands beside you in a breath: you reel.'",
             'BaseCost: 0', 'Flags:', '- IgnoreResistance', '- NoAbsorbOrReflect', 'Type: Spell', 'ChargeTime: 0.5',
             'CastType: FireAndForget', 'TargetType: TargetActor', 'Range: 9999', 'Effects:',
             '- BaseEffect: ' + fk(ID_RUSH_MGEF), '  Data:', f'    Magnitude: {RUSH_STAGGER}']
    write('Spells', 'ZNC_ZenRushShock', ID_RUSH_SPEL, '\n'.join(lines))


def temper_perk():
    """Mod Spell Magnitude x SPELL_TEMPER for spells without ZNC_Mechanic (tab 1) cast at the player, a teammate or a
    commanded actor (tab 2): the Fog Wood Lightborn's temper (Enemy Threat's ZET_BossPerk shape). And his own light
    lands at 0 on him and his Echoes (ID_LIGHT_KYWD)."""
    def cond(data, value, or_flag=False):
        out = ['    - MutagenObjectType: ConditionFloat']
        if or_flag:
            out += ['      Flags:', '      - OR']
        return out + ['      Data:'] + ['        ' + d for d in data] + [f'      ComparisonValue: {value}']
    lines = ['FormKey: ' + fk(ID_TEMPER), 'EditorID: ZNC_ZenSpellTemper', 'SkyrimMajorRecordFlags:', '- NotPlayable',
             'Name:', '  TargetLanguage: English', "  Value: 'Unsent Temper'", 'Description:', '  TargetLanguage: English',
             f"  Value: 'Zen''s spells at you and your allies land at {int(round(SPELL_TEMPER * 100))}% of their strength.'",
             'NumRanks: 1', 'Hidden: True', 'Effects:', '- MutagenObjectType: PerkEntryPointModifyValue', '  Conditions:',
             '  - RunOnTabIndex: 1', '    Conditions:']
    lines += cond(['MutagenObjectType: EPMagic_SpellHasKeywordConditionData', 'Keyword: ' + fk(ID_MECHANIC)], 0)
    lines += ['  - RunOnTabIndex: 2', '    Conditions:']
    lines += cond(['MutagenObjectType: GetIsIDConditionData', 'Object: 000007:' + S], 1, True)
    lines += cond(['MutagenObjectType: GetPlayerTeammateConditionData'], 1, True)
    lines += cond(['MutagenObjectType: IsCommandedActorConditionData'], 1)
    lines += ['  EntryPoint: ModSpellMagnitude', '  PerkConditionTabCount: 3', '  Modification: Multiply',
              f'  Value: {float(SPELL_TEMPER)!r}']
    # his own light (curator 2026-12-06: "THe Aoe on stage 3 also hurts Zen"): Retribution's rune and the storm it
    # leaves (Ghostlight 000805/000814, hazard 000842's spell 00081F: 000806/000807) hit everything in them. His script
    # gives those four effects ZNC_ZenLight at runtime (this plugin does not master Ghostlight); on him and his Echoes
    # (both carry this perk) a spell with it lands at 0, the Kittytail perk shape (tab 1 = the spell).
    lines += ['- MutagenObjectType: PerkEntryPointModifyValue', '  Conditions:', '  - RunOnTabIndex: 1',
              '    Conditions:']
    lines += cond(['MutagenObjectType: EPMagic_SpellHasKeywordConditionData', 'Keyword: ' + fk(ID_LIGHT_KYWD)], 1)
    lines += ['  EntryPoint: ModIncomingSpellMagnitude', '  PerkConditionTabCount: 2', '  Modification: Multiply',
              '  Value: 0']
    write('Perks', 'ZNC_ZenSpellTemper', ID_TEMPER, '\n'.join(lines))


def effect_shader():
    s = read(os.path.join(REF21, 'EffectShaders', 'GhostFXShaderNew - 0D2057_Skyrim.esm.yaml'))
    s = re.sub(r'^FormKey: .*$', 'FormKey: ' + fk(ID_SHADER), s, count=1, flags=re.M)
    s = re.sub(r'^EditorID: .*$', 'EditorID: ZNC_ZenShader', s, count=1, flags=re.M)
    for key, val in (('FillColorKey1', '#00200A30'), ('FillColorKey2', '#00180822'), ('EdgeEffectColor', '#009A50FF'),
                     ('ColorKey1', '#00301048'), ('ColorKey2', '#00401560'), ('ColorKey3', '#00180828')):
        s, k = re.subn(rf"^{key}: '#00[0-9A-F]{{6}}'$", f"{key}: '{val}'", s, flags=re.M)
        assert k == 1, key
    s, k = re.subn(r'^- MembraneGrayscaleColor\n- MembraneGrayscaleAlpha\n', '', s, flags=re.M)   # the colour keys
    assert k == 1
    for key, val in (('FillFullAlphaRatio', '0.5'), ('FillPersistentAlphaRatio', '0.5'),
                     ('EdgeEffectAlphaPulseAmplitude', '0.4'), ('ParticleFullBirthRatio', '90'),
                     ('ParticlePeristentCount', '90')):
        s, k = re.subn(rf'^{key}: [-0-9.]+$', f'{key}: {val}', s, flags=re.M)
        assert k == 1, key
    write('EffectShaders', 'ZNC_ZenShader', ID_SHADER, s)


def echo_blade():
    s = read(SWORD_YAML)
    s = re.sub(r'^FormKey: .*$', 'FormKey: ' + fk(ID_ECHO_BLADE), s, count=1, flags=re.M)
    s = re.sub(r'^EditorID: .*$', 'EditorID: ZNC_EchoBlade', s, count=1, flags=re.M)
    s = set_top(s, 'Name', "Name:\n  TargetLanguage: English\n  Value: 'Echo Blade'\n")
    s = re.sub(r'^ObjectEffect: .*\n', '', s, flags=re.M)               # the Consecrate contact: the real blade's only
    s = re.sub(r'^EnchantmentAmount: .*\n', '', s, flags=re.M)
    # Relentless carries Prophecy's ZP_SmiteEmpowered since 2026-12-05 (a player-perk keyword): the Echoes need none,
    # and this plugin does not master Prophecy (deserialize: "Could not map FormKey to a master index")
    s = re.sub(r'^- [0-9A-F]{6}:Zenderal - Prophecy\.esp\n', '', s, flags=re.M)
    assert 'Prophecy.esp' not in s
    s, k = re.subn(r'^(  NumProjectiles: )', r'  Flags:\n  - CantDrop\n  - NonPlayable\n\1', s, count=1, flags=re.M)
    assert k == 1
    s = s.rstrip('\n') + '\nMajorFlags:\n- NonPlayable\n'
    write('Weapons', 'ZNC_EchoBlade', ID_ECHO_BLADE, s)


def skills(value):
    out = ['PlayerSkills:', '  SkillValues:']
    names = ('OneHanded', 'TwoHanded', 'Archery', 'Block', 'Smithing', 'HeavyArmor', 'LightArmor', 'Pickpocket',
             'Lockpicking', 'Sneak', 'Alchemy', 'Speech', 'Alteration', 'Conjuration', 'Destruction', 'Illusion',
             'Restoration', 'Enchanting')
    for n in names:
        out += [f'  - Key: {n}', f'    Value: {value}']
    out += ['  SkillOffsets:']
    for n in names:
        out += [f'  - Key: {n}', '    Value: 0']
    return out


def zen_npc(donor_text, factions, race, shield_fk):
    """His record: the face donor's winning record (face, EP script kept: guardrail 4), everything else his; his race is
    the knockdown-immune copy of the donor's (race_copy)."""
    t = donor_text
    t, k = re.subn(r'^Race: .*$', 'Race: ' + race, t, count=1, flags=re.M)
    assert k == 1, 'Race'
    t = strip_script(t, DROP_SCRIPT)                                     # EGO's combat music switch, as the camps
    for k in ('IsCompressed', 'MajorRecordFlagsRaw', 'SkyrimMajorRecordFlags', 'MajorFlags', 'Version2', 'ActorEffect',
              'Items', 'Packages', 'PlayerSkills', 'Keywords', 'Perks', 'Template', 'ShortName'):
        blk = top_block(t, k)
        if blk:
            t = t.replace(blk, '', 1)
    t = re.sub(r'^FormKey: .*$', 'FormKey: ' + fk(ID_ZEN), t, count=1, flags=re.M)
    t = re.sub(r'^EditorID: .*$', 'EditorID: ZNC_Zen', t, count=1, flags=re.M)
    if not top_block(t, 'VirtualMachineAdapter'):                       # a guard with no EP reward: Enderal's
        t, k = re.subn(r'^(ObjectBounds:)', lambda m: EP_SCRIPT + m.group(1), t, count=1, flags=re.M)
        assert k == 1, 'ObjectBounds'
    vm = top_block(t, 'VirtualMachineAdapter')
    assert '_00E_EPOnDeath' in vm and vm.count('  - Name: ') == 1, 'the donor carries only its EP reward script'
    vm2, k = re.subn(r'^(      Name: RewardExp\n      Data: )\d+', rf'\g<1>{ZEN_EP}', vm, count=1, flags=re.M)
    assert k == 1, 'RewardExp'
    vm2 = vm2.rstrip('\n') + '\n  - Name: ZNC_ZenScript\n'
    t = t.replace(vm, vm2, 1)
    cfg = ['Configuration:', '  Flags:', '  - Essential', '  - Unique', f'  MagickaOffset: {ZEN_MAGICKA}',
           f'  StaminaOffset: {ZEN_STAMINA}', '  Level:', '    MutagenObjectType: NpcLevel', f'    Level: {ZEN_LEVEL}',
           '  SpeedMultiplier: 100', '  DispositionBase: 35', f'  HealthOffset: {ZEN_HEALTH}']
    t = set_top(t, 'Configuration', '\n'.join(cfg) + '\n')
    t = set_top(t, 'Factions', 'Factions:\n' + ''.join(f'- Faction: {f}\n  Fluff: 0x000000\n' for f in factions))
    t = re.sub(r'^Voice: .*$', 'Voice: ' + fk(ID_VOICE), t, count=1, flags=re.M)
    t = set_top(t, 'AIData', 'AIData:\n  Aggression: Unaggressive\n  Confidence: Foolhardy\n  EnergyLevel: 50\n'
                             '  Mood: Neutral\n  Assistance: HelpsNobody\n  AggroRadiusBehavior: False\n  Warn: 0\n'
                             '  WarnOrAttack: 0\n  Attack: 0\n')
    t = re.sub(r'^Class: .*$', 'Class: ' + CLASS, t, count=1, flags=re.M)
    t = set_top(t, 'Name', "Name:\n  TargetLanguage: English\n  Value: 'Zen, First of the Unsent'\n")
    t = re.sub(r'^CombatStyle: .*$', 'CombatStyle: ' + fk(ID_STYLE0), t, count=1, flags=re.M)
    t = re.sub(r'^DefaultOutfit: .*$', 'DefaultOutfit: ' + fk(ID_OUTFIT), t, count=1, flags=re.M)
    extra = ['Items:', '- Item:', '    Item: ' + SWORD, '    Count: 1', '- Item:', '    Item: ' + shield_fk, '    Count: 1',
             '- Item:', '    Item: ' + GOLD, '    Count: 750',
             'Packages:', '- ' + PACKAGE, 'Perks:', '- Perk: ' + fk(ID_TEMPER), '  Rank: 1',
             '- Perk: ' + fk(ID_NOSTAGGER_PERK), '  Rank: 1',
             'Keywords:', '- ' + BOSS_KYWD, '- ' + TYPE_HUMANOID, '- ' + IMMUNE_PARALYSIS, '- ' + IMMUNE_GRAB]
    anchor = r'^(AttackRace: .*\n)' if re.search(r'^AttackRace: ', t, re.M) else r'^(Race: .*\n)'
    t = re.sub(anchor, lambda m: m.group(1) + '\n'.join(extra) + '\n', t, count=1, flags=re.M)
    assert 'Items:\n' in t, 'AttackRace / Race'
    t, k = re.subn(r'^(Race: .*\n)', lambda m: m.group(1) + 'ActorEffect:\n- ' + fk(ID_NOSTAGGER_SPEL) + '\n', t,
                   count=1, flags=re.M)                               # his footing (no_stagger), the Echo's order
    assert k == 1, 'ActorEffect'
    t = re.sub(r'^(Name:\n(?:  .*\n)+)', lambda m: m.group(1) + '\n'.join(skills(100)) + '\n', t, count=1, flags=re.M)
    t = re.sub(r'^  Health: \d+\n  Magicka: \d+\n  Stamina: \d+\n', '', t, flags=re.M)
    t = re.sub(r'^(  SkillOffsets:\n(?:  - .*\n    .*\n)+)',
               r'\1  Health: %d\n  Magicka: 500\n  Stamina: 400\n' % ZEN_BASE_HEALTH,
               t, count=1, flags=re.M)
    for k in ('HeadParts', 'FaceMorph', 'FaceParts', 'TintLayers'):      # skin = the facegen tint (06)
        assert top_block(t, k), ('face donor lacks', k)
    t, k = re.subn(r'^Height: .*$', f'Height: {HEIGHT}', t, count=1, flags=re.M)
    assert k == 1, 'Height'
    return write('Npcs', 'ZNC_Zen', ID_ZEN, t)


def race_copy(orig_key):
    """RACE ZNC_ZenRace: the original's winning record verbatim, not Playable, + NoKnockdowns, ArmorRace = DefaultRace.
    Head data, tint masks and presets stay the original's, so his facegen reads the same. Returns the copy's FormKey."""
    local, master = orig_key.split(':', 1)
    assert master == S, orig_key
    src = None
    for folder in RACE_WINNERS:
        hits = glob.glob(os.path.join(folder, '* - %s_Skyrim.esm.yaml' % local))
        if hits:
            assert len(hits) == 1, hits
            src = hits[0]
            break
    assert src, orig_key
    s = read(src)
    s, k = re.subn(r'^FormKey: .*$', 'FormKey: ' + fk(ID_RACE), s, count=1, flags=re.M)
    assert k == 1, src
    s, k = re.subn(r'^EditorID: .*$', 'EditorID: ZNC_ZenRace', s, count=1, flags=re.M)
    assert k == 1, src
    flags = list(re.finditer(r'^Flags:\n((?:- \S+\n)+)', s, re.M))         # the race data flags: the one top-level list
    assert len(flags) == 1, (src, len(flags))
    block = flags[0].group(1)
    assert 'NoKnockdowns' not in block and 'FaceGenHead' in block, (src, block)
    kept = [l for l in block.rstrip('\n').split('\n') if l != '- Playable']
    s = s[:flags[0].start(1)] + ''.join(l + '\n' for l in kept) + '- NoKnockdowns\n' + s[flags[0].end(1):]
    assert not re.search(r'^ArmorRace:', s, re.M), src                      # Spriggit writes it last
    s = s.rstrip('\n') + '\nArmorRace: ' + DEFAULT_RACE + '\n'
    masters = set(re.findall(r'[0-9A-F]{6}:(.+?\.es[mpl])\b', s))
    assert masters <= {S, 'Update.esm', F, PLUGIN}, (src, masters)
    return write('Races', 'ZNC_ZenRace', ID_RACE, s)


def echo_npc(race, factions):
    lines = ['FormKey: ' + fk(ID_ECHO), 'EditorID: ZNC_ZenEcho', 'VirtualMachineAdapter:', '  Scripts:',
             '  - Name: ZNC_ZenEchoScript', 'ObjectBounds:', '  First: -22, -14, 0', '  Second: 22, 14, 128',
             'Configuration:', f'  MagickaOffset: 200', '  StaminaOffset: 300', '  Level:',
             '    MutagenObjectType: NpcLevel', f'    Level: {ZEN_LEVEL}', '  SpeedMultiplier: 100',
             '  DispositionBase: 35', f'  HealthOffset: {ECHO_HEALTH}', '  TemplateFlags:', '  - Traits',
             'Factions:'] + [x for f in factions for x in (f'- Faction: {f}', '  Fluff: 0x000000')] + [
             'Template: ' + fk(ID_ZEN), 'Race: ' + race, 'ActorEffect:', '- ' + GHOST_ABILITY, 'AttackRace: ' + race,
             'Items:', '- Item:', '    Item: ' + fk(ID_ECHO_BLADE), '    Count: 1',
             'Perks:', '- Perk: ' + fk(ID_TEMPER), '  Rank: 1', 'Keywords:', '- ' + TYPE_HUMANOID,
             'AIData:', '  Aggression: VeryAggressive', '  Confidence: Foolhardy', '  EnergyLevel: 50',
             '  Mood: Angry', '  Assistance: HelpsAllies', '  AggroRadiusBehavior: False', '  Warn: 0',
             '  WarnOrAttack: 0', '  Attack: 0', 'Packages:', '- ' + PACKAGE, 'Class: ' + CLASS, 'Name:',
             '  TargetLanguage: English', "  Value: 'Echo of Zen'"] + skills(80) + [
             f'  Health: {ECHO_BASE_HEALTH}', '  Magicka: 100', '  Stamina: 200', 'CombatStyle: ' + fk(ID_STYLE0 + 2), 'NAM5: 255',
             f'Height: {HEIGHT}', 'Weight: 50', 'SoundLevel: Normal', 'DefaultOutfit: ' + fk(ID_OUTFIT)]
    write('Npcs', 'ZNC_ZenEcho', ID_ECHO, '\n'.join(lines))


def dialogue():
    qlines = ['FormKey: ' + fk(ID_QUEST), 'EditorID: ZNC_Zen', 'Flags:', '- StartGameEnabled', 'Priority: 80',
              'Type: Misc', 'Name:', '  TargetLanguage: English', "  Value: 'Zen, First of the Unsent'"]
    write('Quests', 'ZNC_Zen', ID_QUEST, '\n'.join(qlines))
    topic_id = {}
    for n, (key, edid, cat, sub, subname, gate) in enumerate(TOPICS):
        local = ID_TOPIC0 + n
        topic_id[key] = (local, edid, gate)
        tdir = os.path.join(ROOT, 'DialogTopics', f'{edid} - {local:06X}_{PLUGIN}')
        os.makedirs(os.path.join(tdir, 'Responses'), exist_ok=True)
        with open(os.path.join(tdir, 'RecordData.yaml'), 'w', encoding='utf-8', newline='\r\n') as fh:
            fh.write('\n'.join(['FormKey: ' + fk(local), 'EditorID: ' + edid, 'Name:', '  TargetLanguage: English',
                                '  Value: ' + edid, 'Quest: ' + fk(ID_QUEST), 'Category: ' + cat, 'Subtype: ' + sub,
                                'SubtypeName: ' + subname]) + '\n')
    assert ID_TOPIC0 + len(TOPICS) <= ID_NOSTAGGER_PERK
    groups = {}
    for suffix, key, text, _, _ in LINES:
        groups.setdefault(key, []).append(suffix)
    prev = {}
    manifest = []
    for n, (suffix, key, text, direction, when) in enumerate(LINES):
        local = ID_INFO0 + n
        assert local <= ID_LAST
        tlocal, tedid, gate = topic_id[key]
        members = groups[key]
        flags = []
        if len(members) > 1:
            flags = ['Random'] + (['RandomEnd'] if suffix == members[-1] else [])
        edid = info_edid(suffix)
        out = ['FormKey: ' + fk(local), 'EditorID: ' + edid]
        line_no = local - ID_INFO0 + 1
        if key in BARK_KEYS:
            out += ['VirtualMachineAdapter:', '  Scripts:', '  - Name: ' + BARK_SCRIPT, '    Properties:',
                    '    - MutagenObjectType: ScriptIntProperty', '      Name: Line', f'      Data: {line_no}',
                    '  ScriptFragments:', '    MutagenObjectType: ScriptFragments', '    FileName: ' + BARK_SCRIPT,
                    '    OnBegin:', '      ExtraBindDataVersion: 1', '      ScriptName: ' + BARK_SCRIPT,
                    '      FragmentName: Fragment_0']
        if gate is not None:
            out += ['VirtualMachineAdapter:', '  Scripts:', '  - Name: ' + LINE_SCRIPT, '    Properties:',
                    '    - MutagenObjectType: ScriptIntProperty', '      Name: Gate', f'      Data: {gate}',
                    '  ScriptFragments:', '    MutagenObjectType: ScriptFragments', '    FileName: ' + LINE_SCRIPT,
                    '    OnBegin:', '      ExtraBindDataVersion: 1', '      ScriptName: ' + LINE_SCRIPT,
                    '      FragmentName: Fragment_0', '    OnEnd:', '      ExtraBindDataVersion: 1',
                    '      ScriptName: ' + LINE_SCRIPT, '      FragmentName: Fragment_1']
        out += (['Flags:', '  Flags:'] + ['  - ' + f for f in flags]) if flags else ['Flags: {}']
        out += ['PreviousDialog: ' + (fk(prev[key]) if key in prev else 'Null'), 'FavorLevel: None', 'Responses:',
                '- EmotionValue: 50', '  ResponseNumber: 1', '  Unknown2: 0x000000', '  Flags:',
                '  - UseEmotionAnimation', '  Unknown3: 0x000000', '  Text:', '    TargetLanguage: English',
                '    Value: ' + q(text), "  ScriptNotes: ''", "  Edits: ''", 'Conditions:',
                '- MutagenObjectType: ConditionFloat', '  Data:', '    MutagenObjectType: GetIsIDConditionData',
                '    Object: ' + fk(ID_ZEN), '  ComparisonValue: 1']
        if key in BARK_KEYS:
            out += ['- MutagenObjectType: ConditionFloat', '  Data:',
                    '    MutagenObjectType: GetGlobalValueConditionData', '    Global: ' + fk(ID_BARK_READY),
                    '  ComparisonValue: 1',
                    '- MutagenObjectType: ConditionFloat', '  CompareOperator: NotEqualTo', '  Data:',
                    '    MutagenObjectType: GetGlobalValueConditionData', '    Global: ' + fk(ID_BARK_LAST),
                    f'  ComparisonValue: {line_no}']
        if key == 'attack':
            out += ['- MutagenObjectType: ConditionFloat', '  CompareOperator: LessThan', '  Data:',
                    '    MutagenObjectType: GetRandomPercentConditionData', f'  ComparisonValue: {ATTACK_CHANCE}']
        if gate is not None:
            out += ['- MutagenObjectType: ConditionFloat', '  Data:',
                    '    MutagenObjectType: GetGlobalValueConditionData', '    Global: ' + fk(ID_SAYGATE),
                    f'  ComparisonValue: {gate}']
        prev[key] = local
        tdir = os.path.join(ROOT, 'DialogTopics', f'{tedid} - {tlocal:06X}_{PLUGIN}')
        with open(os.path.join(tdir, 'Responses', f'{edid} - {local:06X}_{PLUGIN}.yaml'), 'w', encoding='utf-8',
                  newline='\r\n') as fh:
            fh.write('\n'.join(out) + '\n')
        manifest.append((edid, 'Zen', tedid, key, text, direction, when, local))
    # the curator's recording sheet: one recording per line, named as the INFO
    os.makedirs(os.path.dirname(SHEET), exist_ok=True)
    with open(SHEET, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh, quoting=csv.QUOTE_ALL)
        w.writerow(['file', 'npc', 'topic', 'kind', 'text', 'direction', 'when', 'info'])
        for edid, npc, tedid, key, text, direction, when, local in manifest:
            w.writerow([edid, npc, tedid, key, text, direction, when, f'{local:06X}'])
    return len(manifest)


def music():
    """His music types and their tracks (MUSIC)."""
    assert ID_MUSIC_TRACK0 >= ID_MUSIC0 + len(MUSIC) and ID_MUSIC_TRACK0 + len(MUSIC) - 1 <= 0xE7F
    for n, (edid, track, priority, fade, flags) in enumerate(MUSIC):
        write('MusicTracks', track, ID_MUSIC_TRACK0 + n, '\n'.join([
            'FormKey: ' + fk(ID_MUSIC_TRACK0 + n), 'EditorID: ' + track, 'Type: SingleTrack',
            'TrackFilename: ' + MUSIC_PATH + track + '.xwm']))
        write('MusicTypes', edid, ID_MUSIC0 + n, '\n'.join(
            ['FormKey: ' + fk(ID_MUSIC0 + n), 'EditorID: ' + edid, 'Flags:'] + ['- ' + f for f in flags]
            + ['Data:', f'  Priority: {priority}', f'FadeDuration: {fade}', 'Tracks:', '- ' + fk(ID_MUSIC_TRACK0 + n)]))


def final_sound_records():
    """His last words as a plain sound (curator 2026-12-07: "Zens death voice lines still dont play"). Said in bleedout,
    the dialogue line begins and ends in the same second, unvoiced: the 2026-12-05 20:16 log has line 5 begin and end
    at once while every other line ends after its length. ZNC_ZenScript.Defeat plays this SOUN on him then; the .wav is
    07-install-zen-voice.py's decode of the installed .fuz (the same take, as loud), not committed."""
    write('SoundDescriptors', 'ZNC_ZenFinalSD', ID_FINAL_SNDR, '\n'.join([
        'FormKey: ' + fk(ID_FINAL_SNDR), 'EditorID: ZNC_ZenFinalSD', 'Type: Standard', 'Category: ' + VOICE_CATEGORY,
        'SoundFiles:', '- ' + FINAL_SOUND_FILE, 'OutputModel: ' + VOICE_OUTPUT, 'LoopAndRumble: {}', 'Priority: 128']))
    write('SoundMarkers', 'ZNC_ZenFinalSound', ID_FINAL_SOUND, '\n'.join([
        'FormKey: ' + fk(ID_FINAL_SOUND), 'EditorID: ZNC_ZenFinalSound', 'FormVersion: 43',
        'SoundDescriptor: ' + fk(ID_FINAL_SNDR)]))


def death_burst():
    """His death's explosion (curator 2026-12-07 night: "rise up in the air and explode in white and black light, then
    dropping to the floor"; after the 23:04 test: "there's no actual explosion the room just lights up white, use the
    spell effect for Arcane Cross"; then "it needs to burst from Zen in the air not on the floor below him"):
    ZNC_ZenScript.DeathBlast places Ghostlight's own _BL_ExpFlare (Grand Cross's impact; no enchantment, so no damage)
    at his chest where he floats, with the dragon priest's black smoke bursts round it. No record of ours: this checks the flare is what the script expects. Three builds came first, all retired:
    three explosion copies (0xE9C-0xE9E) drawn as purple and blue boxes (21:36: Enderal's ExplosionBlackAndWhite.nif
    names palettes nothing in the list ships and carries strip particles; the vanilla mass illusion meshes hung their
    ground planes in the air in Glorious Gradients' blue and purple); the fight's motes thrown out under a white flash
    (LIGH 0xE9F), seen as the hall lighting up (22:08); Enderal's Shatter Soul explosion redrawn in white (EXPL 0xEB0)
    under the same flash, seen the same way (23:04)."""
    t = read(CROSS_BURST_YAML)
    assert 'Model:' in t and 'File: Light' + chr(92) + 'LightBigExplosion.nif' in t, CROSS_BURST_YAML
    assert 'ObjectEffect:' not in t and 'PlacedObject:' not in t and 'SpawnProjectile:' not in t, \
        ('the flare carries a hit of its own', CROSS_BURST_YAML)


def own_light_conditions():
    """Ghostlight's OWN_LIGHT_SPELLS, copied from the serialized plugin, each effect given 'the target lacks
    ZNC_ZenSpellTemper' (Subject = the target): his storms, rune, swords and beam never land on him or an Echo."""
    cond = ['  Conditions:', '  - MutagenObjectType: ConditionFloat', '    Data:',
            '      MutagenObjectType: HasPerkConditionData', '      Perk: ' + fk(ID_TEMPER), '    ComparisonValue: 0']
    os.makedirs(os.path.join(ROOT, 'Spells'), exist_ok=True)
    for fid in OWN_LIGHT_SPELLS:
        hits = [f for f in os.listdir(GHOSTLIGHT_SPELLS) if f.endswith(f' - {fid}_Ghostlight.esl.yaml')]
        assert len(hits) == 1, (fid, hits)
        t = read(os.path.join(GHOSTLIGHT_SPELLS, hits[0]))
        assert '\n  Conditions:' not in t, (fid, 'already has effect conditions')
        head, eff = t.split('\nEffects:\n', 1)
        blocks = re.findall(r'- BaseEffect: \S+\n  Data:\n(?:    \S+: \S+\n)+', eff)
        assert blocks and ''.join(blocks) == eff, (fid, 'effects not all plain BaseEffect/Data blocks')
        out = head + '\nEffects:\n' + ''.join(b + '\n'.join(cond) + '\n' for b in blocks)
        with open(os.path.join(ROOT, 'Spells', hits[0]), 'w', encoding='utf-8', newline='\r\n') as fh:
            fh.write(out)


def check_light(script):
    """LightPower's base = Kittytail's record: the storm spell's first effect is its Health damage at that magnitude."""
    rec = read(LIGHT_SPELL_YAML)
    m = re.search(r'^Effects:\n- BaseEffect: (\S+)\n  Data:\n    Magnitude: ([0-9.]+)', rec, re.M)
    assert m and m.group(1) == LIGHT_HEALTH_MGEF, (LIGHT_SPELL_YAML, m and m.group(1))
    src = read(script)
    b = re.search(r'^Float Property LIGHT_HEALTH_BASE = ([0-9.]+) AutoReadOnly', src, re.M)
    i = re.search(r'^Int Property LIGHT_SPELL = (0x[0-9A-Fa-f]+) AutoReadOnly', src, re.M)
    assert b and float(b.group(1)) == float(m.group(2)), ('LIGHT_HEALTH_BASE', b and b.group(1), m.group(2))
    assert i and int(i.group(1), 16) == 0x81F, ('LIGHT_SPELL', i and i.group(1))


def motes():
    """Stage 2's motes and the Seconds' ward (curator 2026-12-05: "8 white motes of light ... Randomise 1 of them to be a
    Black color ... the 2nd unsent is immune to all damage (put an effect on him from Dark Hierophant that has swords
    surrounding him) this is removed when you interact with the correct mote"). ZNC_ZenScript places the motes by the
    hall's eight fire bowls (MoteSpot; check_motes asserts the table against the hall) and checks the player's distance
    to the dark one. Since 2026-12-06 the mote of night is an activator (ID_NIGHT_ACTI, its mesh a layer-15 pick
    sphere): touched with the activate key, it opens a 10 s window on the Second, then the ward returns; it moves to
    another bowl every 10 s (curator). The MSTT ZNC_MoteOfNight stays for saves that placed one. The ward is a ghost flag plus this ability, whose effect carries Ghostlight's
    Penance Aura swords _BL_BladesCloakFanInFX (0x85A), set by SKSE MagicEffect.SetHitEffectArt at runtime: this plugin
    does not master Ghostlight."""
    for local, edid, key in ((ID_MOTE_WHITE, 'ZNC_MoteOfLight', 'white'), (ID_MOTE_BLACK, 'ZNC_MoteOfNight', 'black')):
        lo, hi = MOTE_BOUNDS[key]
        write('MoveableStatics', edid, local, '\n'.join([
            'FormKey: ' + fk(local), 'EditorID: ' + edid, 'ObjectBounds:', '  First: %d, %d, %d' % lo,
            '  Second: %d, %d, %d' % hi, 'Model:', '  File: ' + MOTE_MODELS[key]]))
    lo, hi = MOTE_BOUNDS['black']
    write('Activators', 'ZNC_MoteOfNightTouch', ID_NIGHT_ACTI, '\n'.join([
        'FormKey: ' + fk(ID_NIGHT_ACTI), 'EditorID: ZNC_MoteOfNightTouch', 'VirtualMachineAdapter:', '  Scripts:',
        '  - Name: ' + NIGHT_SCRIPT, 'Name:', '  TargetLanguage: English', '  Value: ' + q('Mote of Night'),
        'ActivateTextOverride:', '  TargetLanguage: English', '  Value: ' + q('Touch'), 'ObjectBounds:',
        '  First: %d, %d, %d' % lo, '  Second: %d, %d, %d' % hi, 'Model:', '  File: ' + MOTE_MODELS['black'],
        'Flags: []']))
    for local, edid, color, radius in ((ID_MOTE_WHITE_LIGHT, 'ZNC_MoteOfLightGlow', '#00E8EEFF', 220),
                                       (ID_MOTE_BLACK_LIGHT, 'ZNC_MoteOfNightGlow', '#00682A9A', 200)):
        write('Lights', edid, local, '\n'.join([
            'FormKey: ' + fk(local), 'EditorID: ' + edid, 'ObjectBounds:', '  First: -8, -8, -8', '  Second: 8, 8, 8',
            'Time: -1', f'Radius: {radius}', f"Color: '{color}'", 'Flags:', '- Dynamic', '- Flicker',
            'FalloffExponent: 1', 'FOV: 90', 'NearClip: 2.7052', 'FlickerPeriod: 1.2', 'FlickerIntensityAmplitude: 0.2',
            'FlickerMovementAmplitude: 2', 'FadeValue: 1']))

    def effect(local, edid, name, flags, text):
        write('MagicEffects', edid, local, '\n'.join(
            ['FormKey: ' + fk(local), 'EditorID: ' + edid, 'Name:', '  TargetLanguage: English', '  Value: ' + q(name),
             'Flags:'] + ['- ' + f for f in flags] +
            ['Archetype:', '  MutagenObjectType: MagicEffectArchetype', '  Type: Script', 'CastType: ConstantEffect',
             'TargetType: Self', 'DualCastScale: 1', 'CastingSoundLevel: Silent', 'Sounds: []', 'Description:',
             '  TargetLanguage: English', '  Value: ' + q(text)]))

    def ability(local, edid, name, mgef, text):
        write('Spells', edid, local, '\n'.join([
            'FormKey: ' + fk(local), 'EditorID: ' + edid, 'Name:', '  TargetLanguage: English', '  Value: ' + q(name),
            'EquipmentType: ' + EQUIP_BOTH, 'Description:', '  TargetLanguage: English', '  Value: ' + q(text),
            'Flags:', '- ManualCostCalc', '- IgnoreResistance', '- NoAbsorbOrReflect', 'Type: Ability', 'Effects:',
            '- BaseEffect: ' + fk(mgef), '  Data: {}']))

    ward = 'Blades of light ward the Second of the Unsent, and Zen at the last: nothing harms them until the mote of night is found.'
    effect(ID_WARD_MGEF, 'ZNC_SecondWardEffect', 'Ward of Blades',
           ['NoDuration', 'NoMagnitude', 'NoArea', 'HideInUI', 'Painless', 'FXPersist'], ward)
    ability(ID_WARD_SPEL, 'ZNC_SecondWard', 'Ward of Blades', ID_WARD_MGEF, ward)
    night = 'The mote of night broke the ward of blades: the one it warded can be harmed, for a while.'
    effect(ID_NIGHT_MGEF, 'ZNC_MoteOfNightEffect', 'Mote of Night', ['NoDuration', 'NoMagnitude', 'NoArea', 'Painless'],
           night)
    ability(ID_NIGHT_SPEL, 'ZNC_MoteOfNightBuff', 'Mote of Night', ID_NIGHT_MGEF, night)


def first_set(gear_fk):
    """The Set of the First (FIRST_SET): his pieces, their enchantments, the set bonus, its lists and counter, and the
    reanimation the four-piece bonus casts. Returns the pieces' FormKeys in ZEN_OUTFIT order."""
    assert [g for g, *_ in FIRST_SET] == ZEN_OUTFIT, 'FIRST_SET copies his outfit, in its order'
    assert ID_SET_BONUS0 + len(SET_BONUS) == ID_SET_LIST and ID_SET_RAISE < 0xEB0
    vm = top_block(read(os.path.join(REF21, 'Armors', SET_SRC_ARMOR)), 'VirtualMachineAdapter')
    assert '_00E_ArmorSetScript' in vm and 'ArmorSetListener' in vm, "not 2.1's set script"
    for src, ours in zip(SET_SRC_IDS, (ID_SET_BONUS_LIST, ID_SET_COUNT, ID_SET_LIST)):
        assert vm.count(src) == 1, src
        vm = vm.replace(src, fk(ours))

    def effects(fx):
        out = 'Effects:\n'
        for e, m, low in fx:
            out += '- BaseEffect: ' + (fk(ID_SET_DEAD_MGEF) if e == 'dead' else e) + '\n'
            out += f'  Data:\n    Magnitude: {m}\n' if m else '  Data: {}\n'
            if low:
                out += ('  Conditions:\n  - MutagenObjectType: ConditionFloat\n    CompareOperator: LessThan\n'
                        '    Data:\n      MutagenObjectType: GetActorValuePercentConditionData\n'
                        f'      ActorValue: Health\n    ComparisonValue: {LOW_HEALTH}\n')
        return out

    def base(folder, name):
        s = read(os.path.join(REF21, folder, name))
        return re.sub(r'^Version2: .*\n', '', s, flags=re.M).rstrip('\n') + '\n'   # top_block needs a last newline

    def ids(s, local, edid):
        s, k = re.subn(r'^FormKey: .*$', 'FormKey: ' + fk(local), s, count=1, flags=re.M)
        s, k2 = re.subn(r'^EditorID: .*$', 'EditorID: ' + edid, s, count=1, flags=re.M)
        assert k == k2 == 1, edid
        return s

    ench = base('ObjectEffects', SET_SRC_ENCH)
    pieces = []
    for n, (gkey, suffix, name, value, fx) in enumerate(FIRST_SET):
        el, al = ID_SET_ENCH0 + n, ID_SET_ARMO0 + n
        eedid, aedid = f'ZNC_First{suffix}_Ench', f'ZNC_First{suffix}'
        t = set_top(ids(ench, el, eedid), 'Name', name_block(SET_NAME))
        cost = 772 * len(fx) // 4                       # the Tracker cuirass's 772 for four effects
        t, k = re.subn(r'^Enchantment(Cost|Amount): \d+$', lambda m: f'Enchantment{m.group(1)}: {cost}', t, flags=re.M)
        assert k == 2, eedid
        t = set_top(t, 'Effects', effects([(e, m, False) for e, m in fx]))
        assert t.count('BaseEffect') == len(fx)
        write('ObjectEffects', eedid, el, t)
        src = glob.glob(os.path.join(ROOT, 'Armors', '* - %s.yaml' % gear_fk[gkey].replace(':', '_')))
        assert len(src) == 1, (gkey, src)
        s = read(src[0])
        assert 'VirtualMachineAdapter' not in s and 'ObjectEffect' not in s, gkey
        s = ids(s, al, aedid)
        s = s.replace('EditorID: ' + aedid + '\n', 'EditorID: ' + aedid + '\n' + vm, 1)
        s = set_top(s, 'Name', name_block(name) + f'ObjectEffect: {fk(el)}\n')
        s, k = re.subn(r'^Value: \d+$', f'Value: {value}', s, count=1, flags=re.M)
        assert k == 1, gkey
        write('Armors', aedid, al, s)
        pieces.append(fk(al))
    bonus = base('Spells', SET_SRC_BONUS)
    for i, (text, fx) in enumerate(SET_BONUS):
        local, edid = ID_SET_BONUS0 + i, f'ZNC_FirstSet_{i + 2}Pieces'
        t = set_top(ids(bonus, local, edid), 'Name', name_block(f'{SET_NAME}: Set Bonus ({"I" * (i + 1)})'))
        t = set_top(t, 'Description', name_block(text, 'Description'))
        t = set_top(t, 'Effects', effects(fx))
        assert 'Type: Ability' in t and t.count('BaseEffect') == len(fx), edid
        write('Spells', edid, local, t)
    for local, edid, items in ((ID_SET_LIST, 'ZNC_FirstSet_SetList', pieces),
                               (ID_SET_BONUS_LIST, 'ZNC_FirstSet_Bonuses',
                                [fk(ID_SET_BONUS0 + i) for i in range(len(SET_BONUS))])):
        write('FormLists', edid, local, '\n'.join([f'FormKey: {fk(local)}', f'EditorID: {edid}', 'Items:']
                                                  + [f'- {x}' for x in items]))
    write('Globals', 'ZNC_FirstSet', ID_SET_COUNT, '\n'.join([
        'MutagenObjectType: GlobalShort', f'FormKey: {fk(ID_SET_COUNT)}', 'EditorID: ZNC_FirstSet', 'Data: 0']))
    dead = 'An enemy you slay rises and fights for you for 60 seconds.'
    write('MagicEffects', SET_SCRIPT, ID_SET_DEAD_MGEF, '\n'.join([
        'FormKey: ' + fk(ID_SET_DEAD_MGEF), 'EditorID: ' + SET_SCRIPT, 'VirtualMachineAdapter:', '  Scripts:',
        '  - Name: ' + SET_SCRIPT, 'Name:', '  TargetLanguage: English', '  Value: ' + q('The Dead Remember'),
        'Flags:', '- NoDuration', '- NoMagnitude', '- NoArea', '- Painless', 'Archetype:',
        '  MutagenObjectType: MagicEffectArchetype', '  Type: Script', 'CastType: ConstantEffect', 'TargetType: Self',
        'DualCastScale: 1', 'CastingSoundLevel: Silent', 'Sounds: []', 'Description:', '  TargetLanguage: English',
        '  Value: ' + q(dead)]))
    s = set_top(ids(base('Spells', RAISE_SRC), ID_SET_RAISE, 'ZNC_FirstSetRaise'), 'Name', name_block('The Dead Remember'))
    s = set_top(s, 'Description', name_block(dead, 'Description'))
    s, k = re.subn(r'^(    Magnitude: )20$', rf'\g<1>{RAISE_LEVEL}', s, flags=re.M)
    assert k == 1 and 'TargetType: TargetActor' in s, 'the reanimate record changed'
    write('Spells', 'ZNC_FirstSetRaise', ID_SET_RAISE, s)
    return pieces


def check_script(path, names):
    """The script's AutoReadOnly FormIDs must be this file's."""
    src = read(path)
    for name, value in names.items():
        m = re.search(rf'^Int Property {name} = (0x[0-9A-Fa-f]+) AutoReadOnly', src, re.M)
        assert m and int(m.group(1), 16) == value, (os.path.basename(path), name, m and m.group(1), hex(value))


def no_stagger():
    """Zen keeps his feet (curator 2026-12-08: "make Zen stagger immune"), the Lightborn's pair (FogWood.md): the perk
    zeroes every hit's poise damage (Chocolate Poise Reforged reads the target's Mod Incoming Stagger: no hit, bash,
    power attack or parry breaks his poise), the ability's effect carries Prophecy's ZP_StaggerLockout, which Prophecy's
    Stagger effects and EGO's power-attack XionStagger (Enemy Threat's override) refuse. His Echoes keep staggering."""
    text = "'Zen keeps his feet: no blow breaks his poise, no spell staggers him.'"
    write('Perks', 'ZNC_ZenNoStagger', ID_NOSTAGGER_PERK, '\n'.join([
        'FormKey: ' + fk(ID_NOSTAGGER_PERK), 'EditorID: ZNC_ZenNoStagger', 'SkyrimMajorRecordFlags:', '- NotPlayable',
        'Name:', '  TargetLanguage: English', "  Value: 'Unbroken'", 'Description:', '  TargetLanguage: English',
        '  Value: ' + text, 'NumRanks: 1', 'Hidden: True', 'Effects:',
        '- MutagenObjectType: PerkEntryPointModifyValue', '  EntryPoint: ModIncomingStagger', '  PerkConditionTabCount: 2',
        '  Modification: Multiply', '  Value: 0.0']))
    write('MagicEffects', 'ZNC_ZenNoStaggerEffect', ID_NOSTAGGER_MGEF, '\n'.join([
        'FormKey: ' + fk(ID_NOSTAGGER_MGEF), 'EditorID: ZNC_ZenNoStaggerEffect', 'Name:', '  TargetLanguage: English',
        "  Value: 'Unbroken'", 'MenuDisplayObject: ' + MENU_OBJECT, 'Flags:', '- Recover', '- NoMagnitude', '- NoArea',
        '- NoDuration', '- HideInUI', '- Painless', 'Keywords:', '- ' + LOCKOUT_KW, 'Archetype:',
        '  MutagenObjectType: MagicEffectArchetype', '  Type: Script', 'SkillUsageMultiplier: 1', 'DualCastScale: 1',
        'CastingSoundLevel: Silent', 'Sounds: []', 'Description:', '  TargetLanguage: English', '  Value: ' + text]))
    write('Spells', 'ZNC_ZenAbNoStagger', ID_NOSTAGGER_SPEL, '\n'.join([
        'FormKey: ' + fk(ID_NOSTAGGER_SPEL), 'EditorID: ZNC_ZenAbNoStagger', 'Name:', '  TargetLanguage: English',
        "  Value: 'Unbroken'", 'MenuDisplayObject: ' + MENU_OBJECT, 'EquipmentType: ' + EQUIP_BOTH, 'Description:',
        '  TargetLanguage: English', '  Value: ' + text, 'BaseCost: 0', 'Type: Ability', 'ChargeTime: 0.5',
        'Effects:', '- BaseEffect: ' + fk(ID_NOSTAGGER_MGEF), '  Data:', '    Magnitude: 1.0']))


def build(gear_fk, faction_fk, undead_fks, donor_text, defined, counts):
    """Every Zen record. gear_fk: gear.py key -> FormKey; undead_fks: the dead he raises (roster.ZEN_UNDEAD)."""
    factions = [faction_fk, '005104:' + S]
    write('VoiceTypes', 'ZNC_ZenVoice', ID_VOICE, 'FormKey: ' + fk(ID_VOICE) + '\nEditorID: ZNC_ZenVoice')
    for n, (src, me, ma, ra, st, rel) in enumerate(STYLES):
        combat_style(ID_STYLE0 + n, f'ZNC_ZenStyle{n + 1}', src, (me, ma, ra, st), rel, STYLE_OVERRIDES.get(n + 1))
    write('Keywords', 'ZNC_Mechanic', ID_MECHANIC, f"FormKey: {fk(ID_MECHANIC)}\nEditorID: ZNC_Mechanic\nColor: '#00000000'")
    write('Keywords', 'ZNC_ZenHub', ID_HUB_LINK, f"FormKey: {fk(ID_HUB_LINK)}\nEditorID: ZNC_ZenHub\nColor: '#00000000'")
    write('Keywords', 'ZNC_ZenLight', ID_LIGHT_KYWD,
          f"FormKey: {fk(ID_LIGHT_KYWD)}\nEditorID: ZNC_ZenLight\nColor: '#00000000'")
    temper_perk()
    own_light_conditions()
    mgef_shock()
    no_stagger()
    effect_shader()
    write('FormLists', 'ZNC_ZenSummons', ID_SUMMONS,
          '\n'.join(['FormKey: ' + fk(ID_SUMMONS), 'EditorID: ZNC_ZenSummons', 'Items:'] + ['- ' + u for u in undead_fks]))
    write('Globals', 'ZNC_ZenSayGate', ID_SAYGATE,
          f'MutagenObjectType: GlobalShort\nFormKey: {fk(ID_SAYGATE)}\nEditorID: ZNC_ZenSayGate\nData: 0')
    write('Globals', 'ZNC_ZenBarkReady', ID_BARK_READY,
          f'MutagenObjectType: GlobalShort\nFormKey: {fk(ID_BARK_READY)}\nEditorID: ZNC_ZenBarkReady\nData: 1')
    write('Globals', 'ZNC_ZenBarkLast', ID_BARK_LAST,
          f'MutagenObjectType: GlobalShort\nFormKey: {fk(ID_BARK_LAST)}\nEditorID: ZNC_ZenBarkLast\nData: 0')
    write('Globals', 'ZNC_ZenDefeated', ID_DEFEATED,
          f'MutagenObjectType: GlobalShort\nFormKey: {fk(ID_DEFEATED)}\nEditorID: ZNC_ZenDefeated\nData: 0')
    set_fks = first_set(gear_fk)                                       # he wears the Set of the First, his loot
    write('Outfits', 'ZNC_ZenOutfit', ID_OUTFIT,
          '\n'.join(['FormKey: ' + fk(ID_OUTFIT), 'EditorID: ZNC_ZenOutfit', 'Items:'] + ['- ' + x for x in set_fks]))
    echo_blade()
    race = race_copy(re.search(r'^Race: (\S+)', donor_text, re.M).group(1))
    zen_fk = zen_npc(donor_text, factions, race, gear_fk[SHIELD_KEY])
    echo_npc(race, factions)
    for k in ZEN_OUTFIT:                                                  # his armor fits the copy through DefaultRace
        armo = glob.glob(os.path.join(ROOT, 'Armors', '* - %s.yaml' % gear_fk[k].replace(':', '_')))
        assert len(armo) == 1, (k, armo)
        addons = re.findall(r'^- (.+?)$', top_block(read(armo[0]), 'Armature'), re.M)
        assert addons, (k, 'no Armature')
        for akey in addons:
            hits = glob.glob(os.path.join(ROOT, 'ArmorAddons', '* - %s.yaml' % akey.replace(':', '_')))
            assert len(hits) == 1, (k, akey)
            assert re.search(r'^Race: ' + DEFAULT_RACE + r'$', read(hits[0]), re.M), (k, akey, 'primary race')
    n_lines = dialogue()
    music()
    motes()
    final_sound_records()
    death_burst()
    for f in glob.glob(os.path.join(ROOT, 'Npcs', 'ZNC_Zen*.yaml')):
        bad = sorted(r for r in refs(read(f)) if r not in defined and not r.endswith(PLUGIN)
                     and not r.endswith(RS_PLUGIN) and r not in PLACED_REFS)
        assert not bad, (os.path.basename(f), bad)
    script = os.path.join(ROOT, '..', 'Scripts', 'source', 'ZNC_ZenScript.psc')
    seconds = second_ids()
    assert seconds[1] == seconds[0] + 1, seconds                         # the script picks ID_SECOND0 + 0 or 1
    assert gear_fk[SHIELD_KEY].endswith(':' + PLUGIN), gear_fk[SHIELD_KEY]
    check_script(script, {'ID_ECHO': ID_ECHO, 'ID_STYLE0': ID_STYLE0, 'ID_RUSH_SPEL': ID_RUSH_SPEL,
                          'ID_SHADER': ID_SHADER, 'ID_SUMMONS': ID_SUMMONS, 'ID_SAYGATE': ID_SAYGATE,
                          'ID_DEFEATED': ID_DEFEATED, 'ID_ECHO_BLADE': ID_ECHO_BLADE, 'ID_HUB_LINK': ID_HUB_LINK,
                          'ID_TOPIC0': ID_TOPIC0, 'ID_SWORD': int(SWORD.split(':')[0], 16),
                          'ID_SHIELD': int(gear_fk[SHIELD_KEY].split(':')[0], 16), 'ID_SECOND0': seconds[0],
                          'ID_MUSIC0': ID_MUSIC0, 'ID_MOTE_WHITE': ID_MOTE_WHITE, 'ID_MOTE_BLACK': ID_MOTE_BLACK,
                          'ID_MOTE_WHITE_LIGHT': ID_MOTE_WHITE_LIGHT, 'ID_MOTE_BLACK_LIGHT': ID_MOTE_BLACK_LIGHT,
                          'ID_WARD_MGEF': ID_WARD_MGEF, 'ID_WARD_SPEL': ID_WARD_SPEL, 'ID_NIGHT_SPEL': ID_NIGHT_SPEL,
                          'ID_NIGHT_ACTI': ID_NIGHT_ACTI, 'ID_LIGHT_KYWD': ID_LIGHT_KYWD, 'ID_FINAL_SOUND': ID_FINAL_SOUND,
                          'ID_BARK_READY': ID_BARK_READY, 'ID_BARK_LAST': ID_BARK_LAST, 'ID_FIRST0': ID_SET_ARMO0,
                          'ID_CROSS_BURST': ID_CROSS_BURST,
                          **{'ID_OLD_' + n: int(gear_fk[k].split(':')[0], 16)
                             for n, k in zip(('PLATE', 'GAUNTLETS', 'GREAVES', 'CROWN'), ZEN_OUTFIT)}})
    assert all(gear_fk[k].endswith(':' + PLUGIN) for k in ZEN_OUTFIT), 'his old pieces are this plugin\'s'
    bark = read(os.path.join(ROOT, '..', 'Scripts', 'source', BARK_SCRIPT + '.psc'))
    assert re.search(r'^Int Property Line Auto', bark, re.M) and 'Function Fragment_0(' in bark, BARK_SCRIPT
    line = read(os.path.join(ROOT, '..', 'Scripts', 'source', LINE_SCRIPT + '.psc'))
    assert re.search(r'^Int Property Gate Auto', line, re.M) and 'Function Fragment_0(' in line \
        and 'Function Fragment_1(' in line, LINE_SCRIPT
    check_script(os.path.join(ROOT, '..', 'Scripts', 'source', SET_SCRIPT + '.psc'), {'ID_RAISE': ID_SET_RAISE})
    check_motes(script)
    check_light(script)
    gates = {key: gate for key, _, _, _, _, gate in TOPICS if gate}
    assert all(gates[key] == n + 1 for n, (key, *_rest) in enumerate(TOPICS) if gates.get(key)), 'gate = topic order + 1'
    src = read(script)
    for name, key in (('LINE_INTRO', 'intro'), ('LINE_FINAL', 'final'), ('LINE_DASH', 'dash'), ('LINE_SUMMON', 'summon'),
                      ('LINE_ECHOES', 'echoes'), ('LINE_RUPTURE', 'rupture'), ('LINE_RETURN', 'return'),
                      ('LINE_WARD', 'ward'), ('LINE_SECOND', 'second')):
        m = re.search(rf'^Int Property {name} = (\d+) AutoReadOnly', src, re.M)
        assert m and int(m.group(1)) == gates[key], (name, key)
    counts['ZEN'] += 1
    counts['ZEN lines'] += n_lines
    return zen_fk


def check_motes(script):
    """ZNC_ZenScript.MoteSpot's table must name the hall's eight fire bowls (curator 2026-12-05: the motes go over
    them, not by the columns): each row's (dx, dy) and returned dz = a WinterholdPit01 ref's position minus his hub's,
    within half a unit, every bowl once. Read from the hall's own Spriggit YAML (08-build-hall.py writes it)."""
    body = re.search(r'^Float Function MoteSpot\(.*?^EndFunction', read(script), re.M | re.S).group(0)
    rows = [tuple(map(float, r)) for r in re.findall(
        r'Spot\[0\] = (-?[\d.]+)\s+Spot\[1\] = (-?[\d.]+)\s+Return (-?[\d.]+)', body)]
    cells = glob.glob(os.path.join(ROOT, '..', 'HallESP', 'Cells', '**', 'RecordData.yaml'), recursive=True)
    assert cells, 'no hall cell YAML'
    bowls, hub = [], None
    for c in cells:
        for blk in re.split(r'\n(?=- )', read(c)):
            pos = re.search(r'Position: (-?[\d.]+), (-?[\d.]+), (-?[\d.]+)', blk)
            if not pos:
                continue
            xyz = tuple(map(float, pos.groups()))
            if re.search(r'^  FormKey: ' + re.escape(HALL_HUB) + r'$', blk, re.M):
                hub = xyz
            elif re.search(r'^  Base: ' + re.escape(HALL_BOWL) + r'$', blk, re.M):
                bowls.append(xyz)
    assert hub and len(bowls) == 8, ('hub', hub, 'bowls', len(bowls))
    want = sorted(tuple(round(b[i] - hub[i], 1) for i in range(3)) for b in bowls)
    assert len(rows) == 8, ('MoteSpot rows', len(rows))
    for row in rows:
        near = [w for w in want if all(abs(row[i] - w[i]) <= 0.5 for i in range(3))]
        assert len(near) == 1, ('MoteSpot row matches no bowl', row, want)
        want.remove(near[0])


def second_ids():
    """The Seconds of the Unsent (SECOND_KEYS), local FormIDs in key order, read from the generated NPC files."""
    out = []
    for key in SECOND_KEYS:
        hit = glob.glob(os.path.join(ROOT, 'Npcs', f'{key} - *_{PLUGIN}.yaml'))
        assert len(hit) == 1, (key, hit)
        out.append(int(re.search(r' - ([0-9A-F]{6})_', os.path.basename(hit[0])).group(1), 16))
    return out


def truehud_ini(path):
    """TrueHUD's boss list: Zen and the Seconds of the Unsent (curator 2026-12-05: "make sure Zen has a boss bar and so
    does the 2nd unsent"; the Seconds' records are shared with the tier-IV camps, so they show one there too). TrueHUD
    adds a listed actor's bar when it enters combat with the player and drops it when that combat ends."""
    lines = ['; Zenderal - Necromancers (generated by src/Necromancers/tools/zen.py): TrueHUD boss recognition for Zen,',
             '; First of the Unsent, and the Seconds of the Unsent (his stage 2 calls them; bosses of the tier-IV camps).',
             "; TrueHUD reads every .ini in SKSE/Plugins/TrueHUD/; the NPC key takes the plugin file and the record's",
             '; local FormID. His Echoes are left out on purpose.',
             '[BossRecognition]', f'NPC = {PLUGIN}:0x{ID_ZEN:06X} ; Zen, First of the Unsent']
    for key, local in zip(SECOND_KEYS, second_ids()):
        lines.append(f'NPC = {PLUGIN}:0x{local:06X} ; {key}, Second of the Unsent')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\r\n') as fh:
        fh.write('\n'.join(lines) + '\n')
