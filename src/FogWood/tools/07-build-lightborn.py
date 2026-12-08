r"""The Fog Wood's second layer (curator, 2026-11-20): the wood darkens wave by wave, lantern posts light a spot to
hold each wave, and every 5th wave the fog takes the shape of a dead Lightborn - Tyr, Esara, Morala, Irlanda, Saldrin,
Erodan and lastly Malphas (the seven of Enderal's own book, in the curator's order; renamed from Eon, Cuthbert,
Qyra and Lethani on 2026-11-20 at the curator's request) - each with a fight of their own and a blessing for the player who ends it.

Run AFTER tools/02 (it regenerates the quest this patches; 02 keeps the ZFW_LB_* / ZFW_Dark* / ZFW_Lantern* files it
would otherwise wipe):   python -I src/FogWood/tools/01-build-wood.py ; 02-build-arena.py ; 07-build-lightborn.py

Writes, all in the 0x4200 block (FogWood.md has the table):
  * 10 weathers ZFW_Dark01-10: the wood's own weather with every colour scaled down and the fog pulled in, one step
    per wave (ZFW_ArenaQuest.ApplyDarkness; Weather.SetActive on the tier); FLST ZFW_LB_Darkness lists them. A Lightborn
    wave is tier 0, the wood's own light, and RestoreDarkness brings it back accelerated once the god has landed
    (2026-11-29, curator: 'keep the woods lit up when fighting Lightborn'; the manifest murk had stood over the fight).
  * The emergence (curator, 2026-11-20: 'emerge from the darkness with flourishes of light and heavy fog'): WTHR
    ZFW_LB_Manifest = tier MANIFEST_TIER's colours with the fog pulled to MANIFEST_FOG, in force for the seconds a
    Lightborn manifests; ACTI ZFW_LB_Beam on Argent Verdict's VerdictSmiteBeam.nif (Kittytail's Absolution beam
    stood on end; the mesh ships in Patch Collection, referenced by path, nothing copied); 7 LIGH
    ZFW_LB_ManifestLight<kind> in each god's colour (MANIFEST_COLORS) + FLST ZFW_LB_ManifestLights. The script
    fetches them by FormID (ZFW_ArenaQuest.ManifestBegin), so no quest property and no QUEST_VERSION bump.
  * The spell temper (curator, 2026-11-20, after Tyr's Railbolt nearly killed a 600-Health player from range: 'all
    offensive spells the Lightborn use need toning way down', at least 75%): hidden PERK ZFW_LB_SpellTemper on every
    Lightborn record and the double, Mod Spell Magnitude x SPELL_TEMPER whenever the target is the player (GetIsID
    Player), a teammate or a commanded actor, and the spell has no ZFW_LB_Mechanic keyword (KYWD on the ZFW_LB_Slow
    effect: Chronal Drag and Binding Chains keep their slows). Self-casts (heals, the pillar ward) are untouched, and
    so are Kittytail's, Triumvirate's and Prophecy's records: the player's own copies of these spells keep their
    numbers. Script damage (Esara's marked strike, Erodan's blast, Irlanda's sin) is a share of the player's base
    Health and is not touched here.
  * Esara's Rupture Comet (2026-12-08, curator: 'reduce the amount of damage Esara's fire spell does, considering she
    spams it in a large area'): SPEL ZFW_LB_RuptureComet = Supernova's _SS_BigExpSpell 000810 copied verbatim at
    COMET_MAGNITUDE 120 (was 240; 30 at the player under the temper and the boss bonus), her fourth spell in place of
    the pack's, which LightbornUnlearn takes off a save-loaded Esara. The one record of ours that references a pack:
    Fog Wood masters Supernova.esl since (RecordData.yaml). The explosion (_SS_NukeBigExp) covers 2100 units - Area 80
    on the effect, vanilla Fireball's 15 is 320 - so nothing in the arena stands outside it, and the record is
    ManualCostCalc with no BaseCost: free, while her other three cost 409-604 Magicka, which is the spam. Its ground
    fire (_SS_FireHazardMegaExp: 30 s, radius 24, HazardWallofFireSpell at EGO's 17 per 0.3 s) is cast by the hazard's
    NonActorMagicCaster (GetCasterAsActor is null) and left as it is.
  * Saldrin's buff (2026-12-08 night, curator: 'Saldrin needs a buff, give him an aura that strips the players
    resistances by 75% while his clones are active spawn new clones every 10 seconds ... if all clones are removed
    your resistances return'): ZFW_LightbornScript summons one more double every DOUBLE_EVERY 10 s while fewer than
    DOUBLE_MAX 6 stand (CompactMinions first), and while any stands the player carries SPEL ZFW_LB_AbDissection (a
    constant ability, by file) whose Script-archetype MGEF ZFW_LB_DissectionEffect runs ZFW_LB_DissectionEffect.psc:
    every second each resistance above zero (magic, fire, frost, shock, poison) is damaged to a quarter of what it
    would be and restored on finish; the purple enchant sheen EnchPurpleFXShader 05D607 is the tell. Dissect takes it
    off the moment no double stands and at Finish; the effect leaves by itself on a tick outside the run or the wood.
  * Stagger immunity (2026-12-08 night, curator: 'make all the Ligthborn stagger immune'): hidden PERK ZFW_LB_NoStagger (Mod
    Incoming Stagger x0: Chocolate Poise Reforged multiplies every hit's poise damage by the target's entry point 33, so no
    hit, bash, power attack or FHR parry breaks a god's poise) on all seven NPC records, and constant ability
    ZFW_LB_AbNoStagger whose effect carries Prophecy's ZP_StaggerLockout keyword 000B4C, which Prophecy's ten Stagger effects
    and EGO's power-attack XionStagger refuse (Enemy Threat's 5 s lockout rule, made permanent). FOG WOOD MASTERS
    Zenderal - Prophecy.esp FOR IT (RecordData.yaml; Prophecy loads at 448, Fog Wood at 502). Saldrin's doubles keep
    staggering (not Lightborn; the player's targets). Not covered: a Stagger-archetype effect of a mod that ignores the
    keyword (none known in the list's player kit).
  * Erodan (2026-12-08 night, curator: 'his attacks are not impactful enough', 'I just watched a user spam light attacks with
    1h sword to beat him', 'give Erodan 100% more attack speed', 'make his attack absorb health on his attacks, also add a
    drastic bleed'): WeaponSpeedMult LB_WEAPON_SPEED x ERODAN_SPEED_MULT 2.0 = 2.8 (ZFW_ArenaQuest.SpawnLightborn); Last
    Rite's enchantment is our own ENCH ZFW_LB_LastRite (vanilla EnchWeaponFireDamage03 until then): fire LASTRITE_FIRE
    (EnchFireDamageFFContact), Absorb Health LASTRITE_ABSORB (EnchAbsorbHealthFFContact: he heals what it takes) and MGEF
    ZFW_LB_LastRiteBleed (Health over time, LASTRITE_BLEED a second for LASTRITE_BLEED_SECONDS s, refreshed by every hit,
    Enderal's bloody body shader 144758), which carries ZFW_LB_Mechanic so the whole item escapes the spell temper
    (MagicItem::HasKeyword reads the effects' keywords: EGO's own perks condition on MGEF-only damage keywords), so those
    numbers land, the fire x1.3 under Enemy Threat's boss bonus. The blast's self-stagger (Enderal's Psionic Push stagger on
    himself) stays: his own rite, not the player's, and the opening after a blast is by design.
  * No blessings (2026-12-08 night, curator: 'remove the buffs the lightborn give you after killing them'): the seven
    ZFW_LB_Bless* spells and FLST ZFW_LB_Blessings are still written, never granted; ZFW_ArenaQuest.RemoveBlessings strips an
    older save's at the run's start and end and on a load outside a run.
  * Malphas' Blight (2026-12-08 night, curator: 'When fighting Malphas have all player healing reduced by 60%'): constant
    ability ZFW_LB_AbMalphasBlight on the player from his Begin to his Finish (ZFW_LightbornScript.Blight): MGEF
    ZFW_LB_BlightEffect (Script archetype running ZFW_LB_BlightEffect.psc, which only takes the spell off outside the run;
    PerkToApply = hidden PERK ZFW_LB_BlightPerk: Mod Incoming Spell Magnitude x BLIGHT_HEAL_MULT on a spell, potion or
    enchantment with MagicRestoreHealth 01CEB0 (EGO's Light Magic heals, Apocalypse's, Triumvirate's, FS's Elixirs),
    MagicAlchFortifyHealth 065A31 (Enderal's Life Potions: AlchFortifyHealth 03EAF3, a timed +Health, the caches' potions) or
    MagicAlchRestoreHealth 042503 (Genesungstrank, Medicine, food, Goodberry; Ambrosia carries it too, so its fever relief is
    cut as well - sparing it would need EGO's XionAmbrosia keyword, an EGO master) on an effect; heals that are pure script
    (Magic Patches' Healing Aura percentages) and keyword-less mod heals are not reached) + MGEF ZFW_LB_BlightRegen
    (HealRateMult -BLIGHT_REGEN). No shader: the banner and the active effect are the tell.
  * Pairs (2026-12-08 night, curator: 'after killing all the lightborn, have them spawn in pairs every 5 waves', '2
    different lightborn not 2 of the same'): records unchanged but the banner lightborn_pair; ZFW_ArenaQuest.LightbornWave /
    LightbornPairWave and SpawnLightborn(kind, abSecond) bring kinds 2p and 2p + 1 modulo 7 on wave 40 + 5p.
  * LIGH ZFW_LanternPost: Riften's lamp post mesh as a flickering light (no shadow), three placed per wave on free
    cache markers, taken away when the next wave is called.
  * 7 NPCs ZFW_LB_<name>: faces from Enderal's own NPCs through a Traits template (their facegen ships in Enderal's
    BSA; the Creation Kit on this list exits at launch, so nothing new can be baked), which also fixes each one's
    VOICE TYPE = the folder the curator's recordings go into (tools/03 --set lightborn). Armour: the Dread Sovereign
    Elven Armor (Nexus 183403, FafnyB; installed as its own MO2 mod, never copied: "patches only"), the male Tyrant
    set for Tyr, Saldrin, Erodan and Malphas, the Sovereign set for Esara, Morala and Irlanda, equipped by script from
    the plugin by FormID so Fog Wood masters nothing new (LightbornGear, generated into the quest script between the
    markers). Spells the same way, per kind with Enderal fallbacks: Tyr Elemental Mastery, Esara Constellation,
    EXCEPT a kind with ai_spells=False (Tyr since 2026-11-29): its AI learns no spell and the kind's script throws its
    'bolt' itself (LightbornBolt, generated beside the gear; ZFW_LightbornScript.BoltTick), hammer in hand - the combat
    AI with hand spells sheathed the two-hander to cast, backed off to casting range and parked there.
    Morala Triumvirate's Druid, Irlanda Prophecy's Holy Templar copies, Saldrin Obscure Magic, Erodan Abyssal Wind +
    Entropy, Malphas Dark Hierophant (Ghostlight.esl; curator's pick). Weapons: Tyr the mod's Chorus of Torment,
    Morala its Soulbinder, the other five our own records on open Enderal/EGO models (ZFW_LB_*Weapon).
  * knockdown immunity (curator 2026-11-28, "make all the Lightborn knockdown immune as it causes issues": Tyr, blasted off his
    feet at a trunk, was rushed while ragdolled - the rush's MoveTo laid the body down beside the player - and lay there 20 s;
    recording 14:42): RACE copies ZFW_LB_Race_<original> = the WINNING record of each race the seven faces use (RACE_WINNERS:
    EGO 2.1 Compatibility, DS Unique Races, EGO, base 2.1.4.4, first hit) verbatim, minus Playable, plus the engine's own
    NoKnockdowns flag (atronachs, dragon priests, centurions, mammoths, Enderal's Father's Shadow carry it) and ArmorRace =
    DefaultRace (every Dread Sovereign addon and vanilla skin addon has DefaultRace as its primary race, so the armor and the
    body fit the copy through the parent race), + FLST ZFW_LB_Races (kind -> copy). The Traits template hands each god its
    face AND its race at load, so the quest script SetRace-s the placed actor onto the copy before it is enabled
    (ZFW_ArenaQuest.SpawnLightborn / LightbornRace); each record's own Race: names the copy too. The double keeps its template's race.
  * their fight mechanics live in ZFW_LightbornScript (one per NPC record, Kind 0-6) with the nodes they raise as
    ACTIs ZFW_LB_Pillar / Standard (Enderal's war-camp banner CivilWarBanner02 since 2026-12-07, with Enderal's Nehrimese cloth
    _00E_BannerNehrimesian 0EAC23 hung on its crossbar by Raise since 2026-12-08 - the frame alone is a bare post; the farmhouse banner post
    looked like one more lantern post) / Growth (ZFW_LB_NodeScript counts the player's hits; a Spore Growth, 2026-11-29, goes at one
    hit or a touch, on tools/08's green-lit copy of the mesh, with LIGH ZFW_LB_GrowthLight placed beside it).
  * Ability banners (2026-11-29): objectives OBJ_ABILITY0.. from ABILITY_BANNERS, shown by the generated AbilityBanner(key)
    (ZFW_ArenaQuest.ShowAbility): the large wave-style text for every Lightborn ability. Morala's AI heals (Boon VI, Flash
    Heal) are gone, and taken off a save-loaded Morala (LightbornUnlearn, generated from a kind's 'unlearn').
  * Morala, same evening: four growths round her, a 10 s window, 25% feed (ZFW_LightbornScript); her own Spore Burst bolt (MGEF
    ZFW_LB_SporeBurst = the Myrad poison ball under the Mechanic keyword, SPEL ZFW_LB_SporeBolt, 'bolt' -> LightbornBolt); wood
    elementals (quest property WoodElemental = _26E_ForestElemental 11AAC6) summoned periodically; three more banners.
  * The exit stone's beacon (same evening): LIGH ZFW_StoneBeaconLight + quest property WoodStone (the placed stone 0x961); the
    arena stands the manifest beam on the stone at 1.6x for the whole run (PlaceStoneBeacon).
  * Music (2026-12-07, curator: "add this as the normal wave music" / "I changed the music I want for lightborn"): MUST
    ZFW_LB_WaveTrack / ZFW_LB_BossTrack on Music\Zenderal\FogWood\ZFW_LB_WaveMusic.xwm / ZFW_LB_BossMusic.xwm, the
    curator's licensed AuraSound "Hidden Place" and Synthezx "Tension Bow" (Motion Array), encoded by tools/09 into Patch
    Collection, never committed; the two MUSC cycle them (until then Enderal's Bloodthirst / Prophet). No IsInCombat
    condition on the wave track: it plays through the whole run, the gaps between waves included (curator: "Keep it playing").
    Same night: a theme per god ("lets make the lightborn each have their own theme song", six more Synthezx wavs) - MUST
    ZFW_LB_Track_<god> + MUSC ZFW_LB_Music_<god> for kinds 1-6 (Tyr keeps ZFW_LB_BossTrack / ZFW_LB_Music on Tension Bow),
    FLST ZFW_LB_MusicTypes in kind order, read by FormID in ZFW_ArenaQuest.BossMusic (LightbornTheme; the LightbornMusic
    property is the fallback); THEMES below says which wav is whose (tools/09 encodes them). And more tracks the run's
    type cycles with Hidden Place: MUST ZFW_LB_WaveTrack2 on AuraSound's Bones ("add this as another song to cycle"),
    ZFW_LB_WaveTrack3 on AuraSound's Hide and Seek ("on rotation with the others"); WAVE_WAVS / LB_WAVE_FILES / ID_LB_WAVE_TRACKS.
  * 7 blessings ZFW_LB_Bless<name> (abilities on the player until the run ends) + their effects.
  * dialogue: Misc topics ZFW_LB_Arrive / ZFW_LB_Wounded (script Say, gated by GLOB ZFW_LB_SayGate) and Combat
    topics Attack / PowerAttack / Taunt / Death, 8 lines a Lightborn, each INFO on GetIsID.
  * the quest: Priority 80 (its combat lines beat the voice types' generic ones), the new properties, 7 banner
    objectives (OBJ_LB0 + kind).
"""
import glob
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.normpath(os.path.join(HERE, '..', 'FogWoodESP'))
DATA = os.path.normpath(os.path.join(HERE, '..', 'data'))   # loose files shipped beside the plugin (TrueHUD's boss ini), manifest 'files'
PSC = os.path.join(HERE, '..', 'Scripts', 'source', 'ZFW_ArenaQuest.psc')
REF = os.path.join(ROOT, 'reference', 'base-2.1.4.4')
EGO = os.path.join(ROOT, 'reference', 'mods', 'EGO')
PLUGIN = 'Zenderal - Fog Wood.esp'
SK = ':Skyrim.esm'
FS = ':Enderal - Forgotten Stories.esm'
ID_QUEST, ID_WTHR = 0x804, 0x803

# ---- IDs (FogWood.md "FormID layout")
ID_SAYGATE, ID_LB_LIST, ID_BLESS_LIST, ID_DARK_LIST = 0x4200, 0x4201, 0x4202, 0x4203
ID_LANTERN, ID_AURA_LIGHT, ID_AURA_SHADER, ID_AURA_MGEF, ID_AB_LIGHTBORN = 0x4204, 0x4205, 0x4206, 0x4207, 0x4208
ID_MARK_LIGHT, ID_WARD_SPEL, ID_SLOW_SPEL, ID_CHAINS_SPEL = 0x4209, 0x420A, 0x420B, 0x420C
ID_DARK0, DARK_TIERS = 0x4210, 10
DARK_STEP = 0.075                            # each tier scales every weather colour down by this much more (tier 10 = 25% of the wood's light)
ID_NPC0, ID_DOUBLE = 0x4220, 0x4227
ID_STYLE0 = 0x4230
ID_WEAPON0 = 0x4240                          # Esara bow, Irlanda mace, Saldrin scimitar, Erodan greatsword, Malphas sword
ID_PILLAR, ID_STANDARD, ID_GROWTH = 0x4248, 0x4249, 0x424A
ID_MGEF0 = 0x4250                            # blessing effects (shared by the Lightborn's own ability)
ID_AURA_FX_MGEF, ID_SLOW_MGEF = 0x4260, 0x4262
ID_BLESS0 = 0x4270
ID_TOPIC0 = 0x4290                           # Arrive, Wounded, Attack, PowerAttack, Taunt, Death
ID_INFO0, INFO_STRIDE = 0x42A0, 8            # per Lightborn: arrive, wounded, attack1, attack2, power, taunt1, taunt2, death
ID_MANIFEST_WTHR, ID_BEAM, ID_MLIGHT0, ID_MLIGHT_LIST = 0x42D8, 0x42D9, 0x42DA, 0x42E1   # the emergence: weather, beam, 7 lights (..0x42E0), list
MANIFEST_TIER, MANIFEST_FOG = 7, (900, 850)  # the manifest weather: tier 7's colours, fog far day/night (the tiers end at 1100/1000)
ID_TEMPER_PERK, ID_MECHANIC_KYWD = 0x42E2, 0x42E3   # the spell temper perk; the keyword that exempts our mechanic spells from it
ID_SLOWHANDS_MGEF, ID_SLOWLEFT_MGEF, ID_TIMEBEND_SPEL = 0x42F4, 0x42F5, 0x42F6   # Tyr's time bend on the player (2026-11-28)
ID_RUSHSHOCK_MGEF, ID_RUSH_SPEL = 0x42F7, 0x42F8   # the rush's arrival shock (2026-11-28): Stagger MGEF + the spell a melee god casts on the one it
                                                   # lands beside (ZFW_LightbornScript.Rush)
ID_LB_RACE0, ID_LB_RACE_LIST = 0x42F9, 0x42FD      # knockdown immunity (2026-11-28): RACE copies ZFW_LB_Race_<original> (..0x42FC, one per race the
                                                   # seven faces use) with NoKnockdowns + ArmorRace DefaultRace, FLST ZFW_LB_Races (kind -> copy) the
                                                   # quest script SetRace-s each god onto (LightbornRace)
ID_GROWTH_LIGHT = 0x42FE                           # Morala's Spore Growth glow (2026-11-29): LIGH ZFW_LB_GrowthLight in her manifest green, placed
                                                   # 40 above each growth by ZFW_LightbornScript.Raise, gone with it
ID_SPOREBOLT_MGEF, ID_SPOREBOLT_SPEL = 0x42FF, 0x4300   # Morala's Spore Burst (2026-11-29 evening): a copy of Enderal's Myrad poison ball effect
                                                   # _00E_VoiceMyradPoisonBall 149754 under the Mechanic keyword (untempered) + the SPEL her script
                                                   # throws (LightbornBolt)
ID_STONE_BEACON_LIGHT = 0x4301                     # the exit stone's beacon light (2026-11-29 evening): LIGH ZFW_StoneBeaconLight, warm white, placed
                                                   # with the manifest beam on the stone for the whole run (ZFW_ArenaQuest.PlaceStoneBeacon)
ID_BEND_IN_SOUND = 0x4302                          # SOUN ZFW_LB_TimeBendIn (2026-12-06): the Slow Time shout's in-sound for Tyr's
                                                   # time bend. Its SNDR VOCShoutFXSlowTimeIn 0ADE24 has no SOUN, and Papyrus plays only
                                                   # a SOUN (the script had cast the SNDR to Sound: None, silent since 2026-11-28)
ID_LB_WAVE_TRACK, ID_LB_BOSS_TRACK = 0x4303, 0x4304   # MUST ZFW_LB_WaveTrack / ZFW_LB_BossTrack (2026-12-07): the curator's own music for the
MUSIC_FOLDER = r'Music\Zenderal\FogWood'            # run and Tyr's wave (tools/09 encodes the wavs into Patch Collection)
LB_WAVE_FILE, LB_BOSS_FILE = 'ZFW_LB_WaveMusic.xwm', 'ZFW_LB_BossMusic.xwm'
ID_LB_WAVE_TRACK2 = 0x4305                            # MUST ZFW_LB_WaveTrack2 (2026-12-07 night): the run's second track, cycled with the first
LB_WAVE_FILE2 = 'ZFW_LB_WaveMusic2.xwm'
ID_LB_WAVE_TRACK3 = 0x4313                            # MUST ZFW_LB_WaveTrack3 (2026-12-07 night, "on rotation with the others"): the third
LB_WAVE_FILE3 = 'ZFW_LB_WaveMusic3.xwm'
ID_LB_WAVE_TRACKS = [ID_LB_WAVE_TRACK, ID_LB_WAVE_TRACK2, ID_LB_WAVE_TRACK3]   # the run's tracks, cycled in this order (ZFW_LB_MusicWave)
LB_WAVE_FILES = [LB_WAVE_FILE, LB_WAVE_FILE2, LB_WAVE_FILE3]
ID_LB_THEME_TRACK0, ID_LB_THEME_MUSIC0 = 0x4306, 0x430C   # MUST ZFW_LB_Track_<god> (..0x430B) + MUSC ZFW_LB_Music_<god> (..0x4311) for kinds 1-6: a theme
ID_LB_MUSIC_LIST = 0x4312                             # per god (2026-12-07 night); FLST ZFW_LB_MusicTypes = the 7 types in kind order (Tyr = ZFW_LB_Music);
#                                                     # next free 0x4315 (0x4313 = ID_LB_WAVE_TRACK3, 0x4314 = ID_COMET_SPEL)
ID_JUDGE_WARD_SPEL, ID_JUDGE_WARD_MGEF, ID_REFLECT_PERK = 0x4315, 0x4316, 0x4317   # Irlanda's Ward of Judgement (2026-12-08 evening, curator:
#                                                     # "reflect all damage mechanic when her ward is up, the ward lasts 10 seconds and then goes
#                                                     # on cooldown for 20 seconds"): SPEL ZFW_LB_AbJudgementWard (ability, the vanilla ward art
#                                                     # 018124 as its HitEffectArt, no WardPower: the look only) + MGEF ZFW_LB_JudgementWardFX,
#                                                     # and the hidden PERK ZFW_LB_ReflectAll the Rage DLL (1.20.0 `reflect`) reads: a weapon hit
#                                                     # or a hostile magic Health loss on an actor holding it is dealt to its attacker instead.
#                                                     # ZFW_LightbornScript (IrlandaTick) adds both for JUDGE_WARD_SECONDS, then waits
#                                                     # JUDGE_WARD_COOLDOWN. Next free 0x4323 (0x4318-0x4319 = Saldrin's Dissection, 0x431A-0x4322 =
#                                                     # stagger immunity, Last Rite, Malphas' Blight).
ID_DISSECT_MGEF, ID_DISSECT_SPEL = 0x4318, 0x4319   # Saldrin's Dissection (2026-12-08 night, curator: 'give him an aura that strips the players
#                                                     # resistances by 75% while his clones are active ... if all clones are removed your resistances
#                                                     # return'): MGEF ZFW_LB_DissectionEffect (Script archetype running ZFW_LB_DissectionEffect.psc, the
#                                                     # purple enchant sheen 05D607 as its shader) on constant ability SPEL ZFW_LB_AbDissection, which
#                                                     # ZFW_LightbornScript.Dissect puts on the player while a double stands and takes off when none does
ID_NOSTAGGER_PERK, ID_NOSTAGGER_MGEF, ID_NOSTAGGER_SPEL = 0x431A, 0x431B, 0x431C   # stagger immunity (2026-12-08 night): PERK ZFW_LB_NoStagger
#                                                     # (Mod Incoming Stagger x0 = no Chocolate Poise break) + ability ZFW_LB_AbNoStagger carrying
#                                                     # Prophecy's ZP_StaggerLockout keyword (Prophecy's and EGO's Stagger effects refuse it); the seven
ID_BLEED_MGEF, ID_LASTRITE_ENCH = 0x431D, 0x431E     # Erodan's Last Rite (2026-12-08 night): MGEF ZFW_LB_LastRiteBleed + ENCH ZFW_LB_LastRite (fire, absorb, bleed)
ID_BLIGHT_PERK, ID_BLIGHT_MGEF, ID_BLIGHT_REGEN_MGEF, ID_BLIGHT_SPEL = 0x431F, 0x4320, 0x4321, 0x4322   # Malphas' Blight (2026-12-08 night): PERK
#                                                     # ZFW_LB_BlightPerk (Mod Incoming Spell Magnitude x0.4 on restore-health effects) through MGEF
#                                                     # ZFW_LB_BlightEffect's PerkToApply + MGEF ZFW_LB_BlightRegen (HealRateMult -60), ability ZFW_LB_AbMalphasBlight
ID_COMET_SPEL = 0x4314                                # SPEL ZFW_LB_RuptureComet (2026-12-08): Supernova's Rupture Comet 000810 at COMET_MAGNITUDE,
#                                                     # Esara's fourth spell (LIGHTBORN[1]), the pack's record unlearned on a loaded save
# Which wav is whose (the curator's Motion Array licence; tools/09 encodes them, file names from theme_file()). Picked 2026-12-07 by
# character and by measure (tempo comb on the spectral flux, loudest-quarter RMS): Tyr keeps Tension Bow, the one the curator chose when
# the gods shared a theme and the first god met (~160 BPM); Esara, the archer who leaps away, Unbroken Bow (~140); Morala's grove the
# slowest and quietest piece, Arco Adagio; Irlanda's judgement Burning Strings (~140); Saldrin's doubles and progress Iron Arpeggio (a
# pattern repeating itself, the longest); Erodan's wind and rites Iron Storm (half-time ~70, the heaviest); Malphas, the last, Broken Bow
# (the fastest, ~194). One line each to change.
THEMES = {'Tyr': 'MA_Synthezx_Tension Bow.wav', 'Esara': 'MA_Synthezx_Unbroken Bow.wav', 'Morala': 'MA_Synthezx_Arco Adagio.wav',
          'Irlanda': 'Synthezx_Burning Strings.wav', 'Saldrin': 'MA_Synthezx_Iron Arpeggio.wav', 'Erodan': 'MA_Synthezx_Iron Storm.wav',
          'Malphas': 'MA_Synthezx_Broken Bow.wav'}
WAVE_WAVS = ['MA_AuraSound_HiddenPlace_Main.wav', 'MA_AuraSound_Bones_Main.wav',   # the run's tracks (under --music-dir), cycled, in
             os.path.join('MA_AuraSound_HideAndSeek', 'MA_AuraSound_HideAndSeek_Main.wav')]   # this order; one per LB_WAVE_FILES entry


def theme_file(key):
    """The xwm a god's theme plays from (Tyr's is the first build's ZFW_LB_BossMusic.xwm)."""
    return LB_BOSS_FILE if key == 'Tyr' else 'ZFW_LB_Music_%s.xwm' % key
STONE_REF = 0x961                                  # tools/01's placed exit stone (Base ZFW_FogStone 0x805, at 0, 320, 48): quest property WoodStone
RACE_WINNERS = [os.path.join(ROOT, 'src', 'EGO21Compat', 'EGO21CompatESP', 'Races'),   # Zenderal - EGO 2.1 Compatibility.esp (Ultra 280): 013748
                os.path.join(ROOT, 'reference', 'mods', 'EGODSRaces', 'Races'),         # EGO SE - DS Movement Stamina UNIQUE RACES.esp (279)
                os.path.join(EGO, 'Races'),                                              # Enderal SE - Gameplay Overhaul.esp (62)
                os.path.join(REF, 'Skyrim', 'Races')]                                    # base Enderal 2.1.4.4
RACE_MASTERS = ('Skyrim.esm', 'Update.esm', 'Enderal - Forgotten Stories.esm')          # all a race copy may reference (Fog Wood masters no EGO)
RUSH_STAGGER = 0.5                           # the shock's stagger magnitude (0.25 a flinch, 1 a heavy stagger)
BOSS_KYWD = '090CA9' + SK                    # ActorTypeBoss: the list's boss tag (curator 2026-11-28: 'tag the Lightborn as Bosses'). Enemy Threat's SPID
                                             # gives every carrier ZET_BossPerk + ZET_BossAbility (half damage taken, +30% dealt, 3x poise, a 5 s stagger
                                             # lockout; its enrage skips the arena faction). TrueHUD's boss bars come from our TrueHUD_ZenderalFogWood.ini
BOSS_DEALT = 1.3                             # ZET_BossPerk's ModAttackDamage / ModSpellMagnitude: our own multipliers divide by it (SPELL_TEMPER here,
                                             # LB_DAMAGE_MULT in ZFW_ArenaQuest) so the totals stay the ones the curator approved
TIMEBEND_SLOW, TIMEBEND_HANDS, TIMEBEND_SECONDS = 50, 0.5, 3   # the player's SpeedMult -50, weapon speed -0.5 (base 1), for 3 s (4 until 2026-12-08)
# The slows, cut on 2026-12-08 (curator: 'reduce how often the Lightborn slow you down, Esara especially ... she plays from range
# and dashes away, the slow makes it almost impossible to get to her in time to deal damage'): Esara's Chronal Drag -30% for 3 s
# (was -40% for 5 s), cast every DRAG_EVERY 45 s by ZFW_LightbornScript (was 15 s) and never within 8 s of one of her leaps;
# Irlanda's Binding Chains -90% for 2 s (was 3 s, its text said 2.5), once per CHAINS_COOLDOWN 20 s (ZFW_ArenaQuest; was 8 s);
# Tyr's time bend 3 s every 40 s (was 4 s every 20 s). The magnitudes are the records', the cadence the scripts'.
DRAG_SLOW, DRAG_SECONDS = 30, 3
CHAINS_SLOW, CHAINS_SECONDS = 90, 2
# every Lightborn style, relentless (curator 2026-11-28: 'hyper aggressive when using melee, attacking constantly and fast'):
AGGRESSIVE = {'OffensiveMult': 1.0, 'DefensiveMult': 0.15, 'GroupOffensiveMult': 1.0, 'AvoidThreatChance': 0.0,
              'SpecialAttackMult': 1.0, 'CircleMult': 0.0, 'FallbackMult': 0.0, 'FlankDistance': 0.1, 'StalkTime': 0.0,
              'LongRangeStrafeMult': 0.1}
ARCHER_KEEPS = ('CircleMult', 'FallbackMult', 'FlankDistance', 'StalkTime')   # Esara (csHumanMissile) keeps her distance rules
ID_GLOW_MGEF0, ID_GLOW_SPEL0 = 0x42E4, 0x42EB     # the constant glow (2026-11-20): 7 Light-archetype MGEFs (..0x42EA) on the manifest lights, 7 abilities (..0x42F1)
GLOW_RADIUS, GLOW_FADE = 1000, 2.0                # the manifest lights double as each god's aura: radius / brightness (were 700 / 1)
ID_LB_MUSIC, ID_LB_MUSIC_WAVE = 0x42F2, 0x42F3    # MUSC ZFW_LB_Music / ZFW_LB_MusicWave (2026-11-21): the Lightborn waves' boss music, the run's
                                                  # fight music (next free: 0x42F4)
# Until 2026-12-07 the two types played Enderal's own tracks: the boss type _00E_Battle_Epic_Prophet_NoCond 046F7A ('Prophet (Epic
# Battle Theme)', the one track of _00E_Music_Combat_Epic, which MQ08 / MQ11a / MQ13c / MQ16 Add() for their fights; the _NoCond
# copy because the generic type's 0951F5 carries IsInCombat on the player and the god emerges out of combat), the run type
# _00E_Battle_Regular_Bloodthirst 043343 (FS's Rhalata arena music, whose own IsInCombat condition yielded between waves).
# Alternatives, all shipped: 02F7B7 The Black Guardian (plays once), 02E2C3:FS Battle of the Fleshless, 0B6E26 Bone Hunter.
# Now the curator's own tracks (ID_LB_WAVE_TRACK / ID_LB_BOSS_TRACK, tools/09).
SPELL_TEMPER_TOTAL = 0.25                    # every Lightborn spell at the player lands at this share of its magnitude (curator: at least -75%)...
SPELL_TEMPER = round(SPELL_TEMPER_TOTAL / BOSS_DEALT, 3)   # ...Enemy Threat's boss bonus (BOSS_DEALT) included: the perk itself is 0.192
LB_RESIST_MAGIC, LB_RESIST_ELEMENT = 60, 40  # the aura's resistances (curator 2026-11-28: 'good resistance to spells'; were 40 / 30): an elemental
                                             # spell lands at (1 - 0.6) x (1 - 0.4) = 24%, any other at 40%; the engine caps each at 85
BEAM_MODEL = r'Zenderal\ArgentVerdict\VerdictSmiteBeam.nif'   # Argent Verdict tools/03's sky_beam, in Patch Collection
GROWTH_MESH = r'Zenderal\FogWood\SporeGrowth.nif'           # tools/08: Enderal's NQ07 Blackreach mushroom re-lit in Morala's green, in Patch Collection (2026-11-29)
MANIFEST_COLORS = dict(Tyr='#00FFB040', Esara='#0080B0FF', Morala='#0060E080', Irlanda='#00FFFFFF',
                       Saldrin='#00B060FF', Erodan='#00FF7030', Malphas='#00FFE080')   # war gold, pale blue, green, white, violet, ember, holy gold
OBJ_LB0 = 90
OBJ_ABILITY0 = 100   # the Lightborn abilities' banners (2026-11-29, curator: "when a Spore spawns have the large text appear to notify the
                     # player, like the wave text, do the same for other Lightborn abilities"): one quest objective each, shown by the
                     # generated AbilityBanner(key) through ZFW_ArenaQuest.ShowAbility; keys are what the scripts call
ABILITY_BANNERS = [
    ('tyr_shieldwall', 'Tyr: Shield wall! Break the standard to break the line.'),
    ('tyr_archers', 'Tyr: Archers, loose! Break the standard to silence them.'),
    ('tyr_champions', 'Tyr: Champions, charge! Break the standard to stop them.'),
    ('tyr_standard', "The standard falls. Tyr's soldiers fade with it."),
    ('tyr_timebend', 'Tyr bends time: you move and swing at half speed.'),
    ('esara_drag', 'Esara drags your hour: you move slower.'),
    ('esara_rewind', 'Esara turns back the hour. Strike her three times to break it!'),
    ('esara_rewind_broken', "Esara's rewind breaks. She reels."),
    ('esara_rewind_done', 'Esara: The hour returns to me.'),
    ('esara_mark', 'Esara marks where you stand. Move!'),
    ('morala_growths', 'Morala plants four Spore Growths. Tear them all out within ten seconds!'),
    ('irlanda_ward', "Irlanda's Ward of Judgement rises: every wound you deal her for ten seconds falls on you instead."),
    ('irlanda_ward_down', "Irlanda's ward falls. Strike!"),
    ('irlanda_heal', 'Irlanda: Your healing is a sin. I take it back.'),
    ('irlanda_sorcery', 'Irlanda: Sorcery! Be judged.'),
    ('irlanda_flee', 'Irlanda: You flee? Be bound.'),
    ('saldrin_doubles', 'Saldrin splits. Only the true one chimes.'),
    ('saldrin_memories', 'Saldrin turns your memories against you.'),
    ('erodan_behind', 'Erodan: Behind you.'),
    ('erodan_spent', "Erodan's power slips. He is spent for a moment."),
    ('malphas_pillars', 'Malphas raises blessed pillars. Break them to reach him.'),
    ('malphas_open', 'The last pillar falls silent. Malphas is open to your blade.'),
    ('malphas_bless_far', 'Malphas blesses a pillar. You kept your distance: he mends the more.'),
    ('malphas_bless', 'Malphas blesses a pillar and mends.'),
    ('morala_withered', "The last growth withers. Morala's harvest fails."),
    ('morala_feeds', 'The growths feed Morala. She mends a quarter of her wounds.'),
    ('morala_elementals', 'Morala calls wood elementals from the grove.'),
    ('saldrin_dissect', "Saldrin's doubles take your wards apart: your resistances fall to a quarter while any stands."),
    ('saldrin_mend', 'The last double falls. Your resistances return.'),
    ('malphas_blight', "Malphas' light turns on you: your wounds close at two fifths their pace while he stands."),
    ('lightborn_pair', 'The fog takes two shapes at once.'),
]

MENU_OBJECT = '0435A5' + SK                  # MenuDisplayObject every ability uses
EQUIP_TYPE_BOTH = '013F44' + SK
DREAD = '[FB] Dread Sovereign Armor.esp'
FLINTLOCK_PACK, FLINTLOCK = 'AdventurerFlintlockPack.esp', 'Zenderal - Flintlock Overhaul.esp'
PROPHECY, EGO_ESP, TRIUMVIRATE = 'Zenderal - Prophecy.esp', 'Enderal SE - Gameplay Overhaul.esp', 'Triumvirate - Mage Archetypes.esp'
LOCKOUT_KW = '000B4C:' + PROPHECY             # ZP_StaggerLockout: Prophecy's 10 Stagger effects and EGO's XionStagger (Enemy Threat's override) refuse
                                              # a target with an active effect carrying it; on ZFW_LB_NoStaggerEffect for good (2026-12-08 night). A MASTER since.
BLOODY_SHADER = '144758' + SK                 # _00E_BloodyFXShader: Enderal's blood-splatter body shader (the bleed's and the Blight's tell)
LASTRITE_FIRE, LASTRITE_ABSORB, LASTRITE_BLEED, LASTRITE_BLEED_SECONDS = 10, 20, 15, 8   # Last Rite per hit: fire, Health absorbed, bleed a second x seconds
BLIGHT_HEAL_MULT, BLIGHT_REGEN = 0.4, 60      # Malphas' Blight: incoming heals x0.4 ('reduced by 60%'), HealRateMult -60
SKY = 'Skyrim.esm'
FSF = 'Enderal - Forgotten Stories.esm'   # the FB_* fallback spells are FS-defined records (_54E_SpellChainLightning_NPC 00DB7E...), not Skyrim.esm's
SUPERNOVA = 'Supernova.esl'                 # Constellation Magic (Kittytail), Esara's pack; a MASTER since 2026-12-08 (ZFW_LB_RuptureComet)
SNV_REF = os.path.join(ROOT, 'reference', 'mods', 'ConstellationMagic')   # its serialization (spriggit-decompile-reference)
COMET_MAGNITUDE = 120                       # ZFW_LB_RuptureComet's fire (the pack's 240); x SPELL_TEMPER x BOSS_DEALT = 30 at the player

# Dread Sovereign pieces (tools.json-free: read from the installed plugin's FormIDs, listed 2026-11-20 by esp_scan)
TYRANT = {'default': {'body': 0x801, 'arm': 0x80B, 'armor': 0x80D, 'boots': 0x80E, 'bracers': 0x80F, 'belt': 0x811, 'mask': 0x812,
                      'hip': 0x813, 'legs': 0x814, 'shoulders': 0x815, 'gloves': 0x817, 'helmet': 0x819},
          'dark': {'body': 0x801, 'arm': 0x831, 'armor': 0x835, 'boots': 0x849, 'bracers': 0x84B, 'belt': 0x847, 'mask': 0x84F,
                   'hip': 0x851, 'legs': 0x853, 'shoulders': 0x855, 'gloves': 0x84D, 'helmet': 0x822},
          'bronze': {'body': 0x801, 'arm': 0x830, 'armor': 0x834, 'boots': 0x848, 'bracers': 0x84A, 'belt': 0x846, 'mask': 0x84E,
                     'hip': 0x850, 'legs': 0x852, 'shoulders': 0x854, 'gloves': 0x84C, 'helmet': 0x821}}
SOVEREIGN = {'default': {'body': 0xE9E, 'armor': 0xE9B, 'boots': 0xEBB, 'helmet': 0xE9C, 'mask': 0xE9F, 'gloves': 0xE9D, 'arm': 0xEA5,
                         'shoulders': 0xEA7, 'bracers': 0xEA9, 'elbows': 0xEAB, 'legs': 0xEAD, 'hip': 0xEAF, 'cloth': 0xEB1},
             'dark': {'body': 0xE9E, 'armor': 0xE20, 'boots': 0xEBC, 'helmet': 0xE3A, 'mask': 0xE3C, 'gloves': 0xE32, 'arm': 0xE1C,
                      'shoulders': 0xE48, 'bracers': 0xE28, 'elbows': 0xE2C, 'legs': 0xE44, 'hip': 0xE40, 'cloth': 0xEB1},
             'bronze': {'body': 0xE9E, 'armor': 0xE21, 'boots': 0xEBD, 'helmet': 0xE3B, 'mask': 0xE3D, 'gloves': 0xE33, 'arm': 0xE1D,
                        'shoulders': 0xE49, 'bracers': 0xE29, 'elbows': 0xE2D, 'legs': 0xE45, 'hip': 0xE41, 'cloth': 0xEB1}}
CHORUS_OF_TORMENT, SOULBINDER = 0x82B, 0xE16

# Enderal NPC spells (Skyrim.esm) every kit can fall back on when its pack is not installed
FB_CHAIN, FB_FIREBALL, FB_SPARK, FB_BOON, FB_WARD, FB_DEATHSPARK, FB_DEATHSTORM, FB_BONESPIRIT, FB_FLASHHEAL = \
    0xDB7E, 0xDBB2, 0xDB6A, 0xDB76, 0xF4FD, 0xDB96, 0xDB98, 0xDB88, 0x047FFF

# The seven, in wave order (5, 10, ... 35). face = an Enderal NPC whose record carries face data AND a voice type
# (Traits template: race, sex, face, voice); the voice type names the recordings' folder.
LIGHTBORN = [
    dict(key='Tyr', name='Tyr', title='Father of the Lightborn', sex='M', face='0F772B' + SK, voice='VT_Male_Keeper_01',
         level=70, health=3000, magicka=900, stamina=600, cls='01CE15' + SK, style='csHumanBoss2H', scores=(3.0, 1.0, 1.0, 1.0),
         armour=('tyrant', 'default', ('body', 'arm', 'armor', 'boots', 'bracers', 'belt', 'mask', 'hip', 'legs', 'shoulders', 'gloves', 'helmet')),
         weapon=('mod', CHORUS_OF_TORMENT), shield=None,
         spells=[('KittySpellPack02.esl', 0x82D, FB_FIREBALL), ('KittySpellPack02.esl', 0x82C, FB_CHAIN),
                 ('KittySpellPack02.esl', 0x804, FB_SPARK), (FSF, FB_CHAIN, FB_CHAIN)],
         # ai_spells=False (2026-11-29, curator's recording 16:37: Tyr sheathed the hammer to cast Railbolt / Flare Storm / Diamond
         # Wall, backed off and parked at ~300 units, three traces of three): his AI learns none of the spells above; the script
         # throws the bolt (Railbolt, Enderal's chain lightning without the pack) every BOLT_EVERY s from BOLT_MIN out instead
         ai_spells=False, bolt=('KittySpellPack02.esl', 0x804, FB_CHAIN),
         # Chaos Furnace (_K02_ElementalStormSpell 0x82F) is OUT since 2026-11-20: the curator's two wave-5 crashes were the
         # renderer on its hazard-spawn explosion's particle systems (ElementalMasteryStormHazardSpawnExp.nif, crash-2026-11-20-20-17-05)
         # and on a shock impact the second he first cast (19-06-28); Enderal's chain lightning stands in. Nothing grants it to the player.
         bless=('Tyr\'s Resolve', 'The father of the gods stands at your shoulder: armor rating 300, Health 150.',
                [('Armor', 300), ('Health', 150)]),
         lines=["I was Tyr. Father of the Lightborn, lord of Inodan at the edge of the world. The fog remembers my banners... so raise your blade, and let us see what it remembers of you.",
                "Blood? From this shape? The fog is thorough... Standards! Hold the line!",
                "Inodan!", "Hold the line!", "Kneel before the Father!",
                "I commanded armies before your ancestors learned to count. Form up, or die alone.",
                "Break my standards if you can. My soldiers have no fear left to lose.",
                "Dead again... and still no son to carry the banner. Take it... take it, then..."]),
    dict(key='Esara', name='Esara', title='Goddess of Memories', sex='F', face='0EA874' + SK, voice='VT_Female_Mage01',
         level=75, health=3200, magicka=1200, stamina=500, cls='013181' + SK, style='csHumanMissile', scores=(0.5, 2.5, 3.2, 1.0),
         armour=('sovereign', 'default', ('body', 'armor', 'boots', 'helmet', 'gloves', 'arm', 'shoulders', 'bracers', 'elbows', 'legs', 'hip', 'cloth')),
         weapon=('own', 0), shield=None,
         spells=[('Supernova.esl', 0x814, FB_SPARK), ('Supernova.esl', 0x815, FB_CHAIN), ('Supernova.esl', 0x817, FB_SPARK),
                 (PLUGIN, ID_COMET_SPEL, FB_FIREBALL)],   # ZFW_LB_RuptureComet: the pack's Rupture Comet 0x810 at COMET_MAGNITUDE (2026-12-08)
         unlearn=[(SUPERNOVA, 0x810)],   # the full-strength comet, taken off a save-loaded Esara (LightbornUnlearn)
         bless=('Esara\'s Remembrance', 'The goddess of memories gives your hours back: every kill in the Fog Wood restores 15% of your Health.',
                [('Remembrance', 1)]),
         lines=["You are early. Or late... from the halls of memory it is hard to tell. I am Esara. I kept every hour the gods ever lived. Here the fog keeps mine.",
                "Let me turn the hour back. Stop me, if you can read the moment.",
                "Too slow.", "I remember this.", "Your moment has passed!",
                "I have seen this fight end a hundred ways. In most of them you die standing exactly there.",
                "Move, mortal. The strike is already falling.",
                "So this is the hour the fog kept for me... I remember it now."]),
    dict(key='Morala', name='Morala', title='The Word of Kilé', sex='F', face='0F770C' + SK, voice='VT_Female_Noblewoman01',
         level=80, health=3400, magicka=1500, stamina=500, cls='013177' + SK, style='csSpellsword', scores=(1.0, 4.0, 1.0, 1.0),
         armour=('sovereign', 'default', ('body', 'armor', 'boots', 'helmet', 'gloves', 'arm', 'shoulders', 'bracers', 'elbows', 'legs', 'hip', 'cloth')),
         weapon=('mod', SOULBINDER), shield=None,
         spells=[(TRIUMVIRATE, 0x27F3B2, FB_DEATHSPARK), (TRIUMVIRATE, 0x2A7C1B, FB_CHAIN), (TRIUMVIRATE, 0x27F3B4, FB_SPARK),
                 (TRIUMVIRATE, 0x423DB0, FB_FIREBALL)],   # Boon VI + Flash Heal dropped 2026-11-29 (curator: "she just infinitely heals"): her healing is the growths' alone
         unlearn=[(SKY, FB_BOON), (SKY, FB_FLASHHEAL)],   # taken off a save-loaded Morala by the generated LightbornUnlearn
         bolt=(PLUGIN, 0x4300, FB_SPARK),   # ZFW_LB_SporeBolt (ID_SPOREBOLT_SPEL), thrown by the script every BOLT_EVERY s on top of her AI's casts (2026-11-29 evening: "her spell seems pretty weak")
         bless=('Morala\'s Word', 'The holy tongue speaks through you: Mana regenerates 150% faster, Mana 100.',
                [('MagickaRegen', 150), ('Magicka', 100)]),
         lines=["Every soul on Vyn speaks because of me. I gave them the Word... and they used it to pray to a corpse. I am Morala. Let the groves of Kilé grow once more.",
                "Grow... grow! Feed me, my children of root and spore!",
                "Wither!", "Take root!", "Give me your life!",
                "Burn my growths if you must. Each one I plant drinks a little more of you.",
                "I taught the world to speak. Not one of them ever said thank you.",
                "The groves... fall silent... at last... no more words..."]),
    dict(key='Irlanda', name='Irlanda', title='Goddess of Judgement', sex='F', face='0F7705' + SK, voice='VT_Female_Keeper',
         level=85, health=3800, magicka=1400, stamina=600, cls='013177' + SK, style='csSpellsword', scores=(2.0, 1.5, 1.0, 1.0),
         armour=('sovereign', 'bronze', ('body', 'armor', 'boots', 'helmet', 'mask', 'gloves', 'arm', 'shoulders', 'bracers', 'elbows', 'legs', 'hip', 'cloth')),
         weapon=('own', 1), shield=None,
         spells=[(PROPHECY, 0xA3C, FB_SPARK), (PROPHECY, 0xA3E, FB_CHAIN), (PROPHECY, 0xA40, FB_DEATHSPARK), (PROPHECY, 0xA3A, FB_WARD),
                 (SKY, FB_FIREBALL, FB_FIREBALL), (SKY, FB_WARD, FB_WARD), (SKY, FB_BOON, FB_BOON)],
         # Wrath of the Heavens (PROPHECY 0xA43) left her kit on 2026-11-29 20:36: a render-thread crash (crash-2026-11-29-20-36-38) drawing its
         # light-shaft scatter projectile ZP_Holy_LightshaftScatterProj 0xA4B (Lightpower\HolyBoltProj.nif "Flash03", under Community Shaders'
         # LightLimitFix pass) in the Fog Wood cell - the shape of Tyr's wave-5 crashes on Chaos Furnace's hazard particles; Enderal's Fireball
         # stands in, and a save-loaded Irlanda has it taken off (unlearn). PlayerSinned's Hallowed Flare beam (0xA3C) scatters nothing.
         unlearn=[(PROPHECY, 0xA43)],
         bless=('Irlanda\'s Scales', 'The goddess of judgement weighs for you: fire, frost and shock resistance 50, magic resistance 25.',
                [('ResistFire', 50), ('ResistFrost', 50), ('ResistShock', 50), ('ResistMagic', 25)]),
         lines=["Irlanda, who weighed every deed on Vyn and found most of them wanting. The fog has called the court to order. You stand accused. Begin.",
                "You strike a judge? The court does not adjourn. Every sin is written.",
                "Judgement!", "Confess!", "Be bound!",
                "You heal, you flee, you hide behind sorcery. I see every sin, and I answer each in kind.",
                "Change your ways, mortal, or the chains find you again.",
                "The verdict... was mine to give... not yours... the scales... fall..."]),
    dict(key='Saldrin', name='Saldrin', title='God of Knowledge and Progress', sex='M', face='132E83' + SK, voice='VT_Male_MyradWarden',
         level=90, health=4200, magicka=1600, stamina=600, cls='013177' + SK, style='csSpellsword', scores=(1.5, 2.0, 1.0, 3.0),
         armour=('tyrant', 'bronze', ('body', 'arm', 'armor', 'boots', 'bracers', 'belt', 'hip', 'legs', 'shoulders', 'gloves', 'helmet')),
         weapon=('own', 2), shield=None, pistol=True,
         spells=[('KittySpellPack01.esl', 0x821, FB_CHAIN), ('KittySpellPack01.esl', 0x827, FB_FIREBALL), ('KittySpellPack01.esl', 0x82A, FB_SPARK),
                 ('KittySpellPack01.esl', 0x829, FB_CHAIN), ('KittySpellPack01.esl', 0x82C, FB_SPARK), ('KittySpellPack01.esl', 0x831, FB_FIREBALL)],
         bless=('Saldrin\'s Insight', 'The god of progress quickens you: Stamina 100, Stamina regenerates 100% faster, you move 10% faster.',
                [('Stamina', 100), ('StaminaRegen', 100), ('Speed', 10)]),
         lines=["Which of us do you see? I am Saldrin. I gave Vyn its knowledge and its engines, and the fog shows me everything you were. Let us see what it can show you.",
                "You found the true one. Then I will show you the ones you killed.",
                "Here! No, here.", "Look again.", "Nothing you see is real!",
                "Your old enemies walk in this fog. I only remind them of your face.",
                "Listen, not look. The fog lies to the eye before it lies to the ear.",
                "No illusion... this one... is true... I know... nothing..."]),
    dict(key='Erodan', name='Erodan', title='God of the Old Rites', sex='M', face='0A9622' + SK, voice='VT_Male_Nehrimese_Officer01',
         level=95, health=4600, magicka=1500, stamina=700, cls='01CE15' + SK, style='csHumanBoss2H', scores=(3.0, 1.0, 1.0, 1.0),
         armour=('tyrant', 'dark', ('body', 'arm', 'armor', 'boots', 'bracers', 'belt', 'hip', 'legs', 'shoulders', 'gloves')),
         weapon=('own', 3), shield=None,
         spells=[('Aero.esl', 0x867, FB_DEATHSPARK), ('Aero.esl', 0x868, FB_CHAIN), ('Aero.esl', 0x86F, FB_FIREBALL), ('Aero.esl', 0x86A, FB_SPARK),
                 (SKY, FB_DEATHSTORM, FB_DEATHSTORM), (SKY, FB_DEATHSPARK, FB_DEATHSPARK), (SKY, FB_BONESPIRIT, FB_BONESPIRIT)],
         bless=('Erodan\'s Fire', 'The last rite burns in you: weapons swing 15% faster, melee damage 15, 15% chance to absorb a spell.',
                [('WeaponSpeed', 0.15), ('MeleeDamage', 15), ('Absorb', 15)]),
         lines=["Erodan. Wisdom, they called me, and the old rites. Then Nehrim rose and burned the temples, and I learned the last rite there is. The fog doesn't bind me... it can barely hold me.",
                "It's slipping... the fire wants out. Good. Let it.",
                "Burn with me!", "Behind you.", "Everything breaks!",
                "Stay close. When I lose my grip, I'd hate to burn alone.",
                "Wisdom is knowing it all ends in fire. The old rites only chose the hour.",
                "Finally... quiet... tell Nehrim... its old god... laughed..."]),
    dict(key='Malphas', name='Malphas', title='Guardian of the Gods', sex='M', face='0BECF9' + SK, voice='VT_Male_Priest',
         level=100, health=5500, magicka=1800, stamina=800, cls='013176' + SK, style='csHumanBoss1H', scores=(2.5, 1.2, 1.0, 1.0),
         armour=('tyrant', 'dark', ('body', 'arm', 'armor', 'boots', 'bracers', 'belt', 'mask', 'hip', 'legs', 'shoulders', 'gloves', 'helmet')),
         weapon=('own', 4), shield='13C557' + SK,          # Masterly Keeper Shield (EGO)
         spells=[('Ghostlight.esl', 0x869, FB_SPARK), ('Ghostlight.esl', 0x86A, FB_CHAIN), ('Ghostlight.esl', 0x86B, FB_FIREBALL),
                 ('Ghostlight.esl', 0x86C, FB_CHAIN), ('Ghostlight.esl', 0x828, FB_WARD),
                 (SKY, FB_BOON, FB_BOON)],
         # Ordinance of Light (Ghostlight 0x821) left his kit on 2026-12-05: its dome places explosion _BL_ExpMegaDome 000849
         # (Light\LightDomeMegaExplosion.nif) 5.96 s after the cast, and drawing it crashed the render thread under Community
         # Shaders' LightLimitFix pass (crash-2026-12-05-12-33-57, Necromancers' Zen casting it) - this family's fourth spell.
         unlearn=[('Ghostlight.esl', 0x821)],
         bless=('Malphas\' Guard', 'The guardian of the gods guards you: Health, Mana and Stamina 200, armor rating 100, 15% of damage reflected.',
                [('Health', 200), ('Magicka', 200), ('Stamina', 200), ('Armor', 100), ('Reflect', 15)]),
         lines=["I am Malphas. Guardian of the gods, founder of the Order, the one they still pray to. They never told them I was dead. The fog did. Come, Prophet... or whatever you are. Let a dead god stand guard one more time.",
                "My pillars... bless me! I will not fall while one of them stands!",
                "Sacred duty!", "Back, heretic!", "By the Light!",
                "Step back from me and I grow stronger. Faith is like that. Come closer and prove yours.",
                "Break the pillars if you dare. Each one is a prayer, and prayers are all I have left.",
                "Tell the Order... their god... was never there... only the fog... and the dark..."]),
]
LINE_SLOTS = ['arrive', 'wounded', 'attack_1', 'attack_2', 'power', 'taunt_1', 'taunt_2', 'death']
# own weapons: (source yaml in EGO's Weapons, name, damage, enchantment local id, charge, description)
# Damage capped 2026-11-20 (curator: 'cap melee'; was 48 / 52 / 50 / 70 / 60 with LB_DAMAGE_MULT 1.6): at skill 100 a hit is
# damage x 1.5, a power attack x2, and EGO's Adept x1.6 on top, so 34 = 163 + the enchantment before armor; Tyr's mod hammer (23) is below the cap.
OWN_WEAPONS = [
    ('_05E_45_Unique_KileanBow - 03C5B3', 'Thread of Ages', 28, '045C39', 3000, "Esara's bow. Its string was cut from an hour nobody lived."),
    ('_45E_Unique_SelnasCrusher - 022F0F', 'Scales of Irlanda', 32, '0AA15B', 3000, 'The mace the judge brought to every verdict.'),
    ('_00E_FS_NQR05_ZarAhSabre - 02E190', 'Golden River', 30, '045F6F', 3000, "Saldrin's blade, bent like the two rivers of Qyra."),
    ('_04E_30_CommanderGreatsword - 090A15', 'Last Rite', 34, 'own:%X' % ID_LASTRITE_ENCH, 3000, "Erodan's greatsword. The one rite he kept."),   # our ENCH since 2026-12-08 night (was EnchWeaponFireDamage03 045C2C)
    ('_05E_45_Unique_AlRashimsHeritage - 15037B', "Guardian's Oath", 32, '05B46E', 3000, 'The sword Malphas swore the Order on.'),
]
# blessing effect records: tag -> (EditorID, name, ActorValue, flags)
EFFECTS = {
    'Armor': ('ZFW_LB_B_Armor', 'Lightborn Armor', 'DamageResist'),
    'Health': ('ZFW_LB_B_Health', 'Lightborn Health', 'Health'),
    'Magicka': ('ZFW_LB_B_Magicka', 'Lightborn Mana', 'Magicka'),
    'Stamina': ('ZFW_LB_B_Stamina', 'Lightborn Stamina', 'Stamina'),
    'MagickaRegen': ('ZFW_LB_B_MagickaRegen', 'Lightborn Mana Regeneration', 'MagickaRateMult'),
    'StaminaRegen': ('ZFW_LB_B_StaminaRegen', 'Lightborn Stamina Regeneration', 'StaminaRateMult'),
    'ResistFire': ('ZFW_LB_B_ResistFire', 'Lightborn Fire Resistance', 'ResistFire'),
    'ResistFrost': ('ZFW_LB_B_ResistFrost', 'Lightborn Frost Resistance', 'ResistFrost'),
    'ResistShock': ('ZFW_LB_B_ResistShock', 'Lightborn Shock Resistance', 'ResistShock'),
    'ResistMagic': ('ZFW_LB_B_ResistMagic', 'Lightborn Magic Resistance', 'ResistMagic'),
    'Speed': ('ZFW_LB_B_Speed', 'Lightborn Speed', 'SpeedMult'),
    'WeaponSpeed': ('ZFW_LB_B_WeaponSpeed', 'Lightborn Weapon Speed', 'WeaponSpeedMult'),
    'MeleeDamage': ('ZFW_LB_B_MeleeDamage', 'Lightborn Melee Damage', 'MeleeDamage'),
    'Absorb': ('ZFW_LB_B_Absorb', 'Lightborn Spell Absorption', 'AbsorbChance'),
    'Reflect': ('ZFW_LB_B_Reflect', 'Lightborn Reflect Damage', 'ReflectDamage'),
    'Remembrance': ('ZFW_LB_B_Remembrance', "Esara's Remembrance", None),      # script-read marker (ZFW_ArenaQuest.ProcessDeaths)
}
EFFECT_ORDER = list(EFFECTS)
STYLE_SRC = {'csHumanBoss2H': '03DECF', 'csHumanBoss1H': '03DECE', 'csHumanMissile': '03BE1D', 'csSpellsword': '107812'}
SPAWN_PACKAGE = '01B217' + SK


def fk(local):
    return '%06X:%s' % (local, PLUGIN)


def quoted(text):
    return "'" + text.replace("'", "''") + "'"


def write(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\r\n') as fh:
        fh.write('\n'.join(lines) + '\n')


def read(path):
    return open(path, 'rb').read().decode('utf-8').replace('\r\n', '\n')


def obj(name, key):
    return ['    - MutagenObjectType: ScriptObjectProperty', '      Name: ' + name, '      Object: ' + key]


def intprop(name, value):
    return ['    - MutagenObjectType: ScriptIntProperty', '      Name: ' + name, '      Data: %d' % value]


def ego_key(folder, local):
    """FormKey of an EGO reference record by local id (its file name carries the master)."""
    hits = glob.glob(os.path.join(EGO, folder, '* - %s_*.yaml' % local))
    assert len(hits) == 1, (folder, local, hits)
    key = os.path.basename(hits[0]).split(' - ', 1)[1].rsplit('.yaml', 1)[0].replace('_', ':', 1)
    assert key.endswith((SK, FS)), (folder, local, key, 'an EGO-only record would master EGO: pick a Skyrim.esm / FS one')
    return key


def scaled(color, f):
    """A quoted Spriggit colour ('#00RRGGBB') scaled by f. Until 2026-11-28 the quote was counted as a digit, so every
    tier colour was read one hex digit late ('#001D2023' -> r 01, g D2, b 02): the darkness tiers were random hues, not
    darker (ambient #0000C101 at tier 1). Asserted on the base ambient below."""
    h = color.strip("'")
    assert h.startswith('#00') and len(h) == 9, color
    r, g, b = int(h[3:5], 16), int(h[5:7], 16), int(h[7:9], 16)
    return "'#00%02X%02X%02X'" % (int(r * f), int(g * f), int(b * f))


assert scaled("'#001D2023'", 0.5) == "'#000E1011'", scaled("'#001D2023'", 0.5)


def clean_outputs():
    """Our files only (02 wipes the rest of these folders and keeps ours)."""
    for sub in ('Weathers', 'Lights', 'EffectShaders', 'MagicEffects', 'Spells', 'Npcs', 'CombatStyles', 'Weapons', 'Activators',
                'FormLists', 'Globals', 'MusicTypes', 'Races', 'Perks', 'ObjectEffects'):
        for f in glob.glob(os.path.join(OUT, sub, 'ZFW_LB_*')) + glob.glob(os.path.join(OUT, sub, 'ZFW_Dark*')) + glob.glob(os.path.join(OUT, sub, 'ZFW_Lantern*')):
            os.remove(f)
    for d in glob.glob(os.path.join(OUT, 'DialogTopics', 'ZFW_LB_*')):
        shutil.rmtree(d)


def weathers():
    base = read(os.path.join(OUT, 'Weathers', 'ZFW_FogWoodWeather - %06X_%s.yaml' % (ID_WTHR, PLUGIN)))
    far = int(re.search(r'^FogDistanceDayFar: (\d+)', base, re.M).group(1))
    nfar = int(re.search(r'^FogDistanceNightFar: (\d+)', base, re.M).group(1))
    out = []
    tiers = {}
    for t in range(1, DARK_TIERS + 1):
        f = 1.0 - DARK_STEP * t                  # tier 10 = 25% of the wood's own light (2026-11-28; the 35% design never showed: scaled() bug)
        w = base
        lines = []
        for line in w.split('\n'):
            if 'Color' in line or re.match(r'^\s+(Directional[XYZ](Plus|Minus)|Sunrise|Day|Sunset|Night|EarlySunrise|LateSunrise|EarlySunset|LateSunset): ', line):
                if 'LightningColor' in line or 'Specular' in line:
                    lines.append(line)
                    continue
                line = re.sub(r"'#00[0-9A-F]{6}'", lambda m: scaled(m.group(0), f), line)
            lines.append(line)
        w = '\n'.join(lines)
        w = re.sub(r'^FormKey: .*$', 'FormKey: ' + fk(ID_DARK0 + t - 1), w, count=1, flags=re.M)
        w = re.sub(r'^EditorID: .*$', 'EditorID: ZFW_Dark%02d' % t, w, count=1, flags=re.M)
        # the fog stays at the wood's own distance on every tier (2026-11-28, curator: 'lower the fog and have the
        # darkness get more intense instead'; until then it closed from 2500 to 1100 over the tiers and hid the lanterns)
        w = re.sub(r'^FogDistanceDayFar: .*$', 'FogDistanceDayFar: %d' % far, w, flags=re.M)
        w = re.sub(r'^FogDistanceNightFar: .*$', 'FogDistanceNightFar: %d' % nfar, w, flags=re.M)
        write(os.path.join(OUT, 'Weathers', 'ZFW_Dark%02d - %06X_%s.yaml' % (t, ID_DARK0 + t - 1, PLUGIN)), w.rstrip('\n').split('\n'))
        out.append(fk(ID_DARK0 + t - 1))
        tiers[t] = w
    # the emergence's heavy fog: tier MANIFEST_TIER's light, the fog pulled to MANIFEST_FOG (not in the Darkness list)
    m = tiers[MANIFEST_TIER]
    m = re.sub(r'^FormKey: .*$', 'FormKey: ' + fk(ID_MANIFEST_WTHR), m, count=1, flags=re.M)
    m = re.sub(r'^EditorID: .*$', 'EditorID: ZFW_LB_Manifest', m, count=1, flags=re.M)
    m, k1 = re.subn(r'^FogDistanceDayFar: .*$', 'FogDistanceDayFar: %d' % MANIFEST_FOG[0], m, flags=re.M)
    m, k2 = re.subn(r'^FogDistanceNightFar: .*$', 'FogDistanceNightFar: %d' % MANIFEST_FOG[1], m, flags=re.M)
    assert k1 == 1 and k2 == 1
    write(os.path.join(OUT, 'Weathers', 'ZFW_LB_Manifest - %06X_%s.yaml' % (ID_MANIFEST_WTHR, PLUGIN)), m.rstrip('\n').split('\n'))
    return [fk(ID_WTHR)] + out


def light(local, edid, radius, color, flags, model=None, bounds=None, name=None, fade=1.0):
    lines = ['FormKey: ' + fk(local), 'EditorID: ' + edid]
    if bounds:
        lines += ['ObjectBounds:', '  First: %s' % bounds[0], '  Second: %s' % bounds[1]]
    if model:
        lines += ['Model:', '  File: ' + model, '  Data: 0x020000000000000000000000']
    if name:
        lines += ['Name:', '  TargetLanguage: English', '  Value: ' + quoted(name)]
    lines += ['Time: -1', 'Radius: %d' % radius, "Color: '%s'" % color] + (['Flags:'] + ['- ' + f for f in flags] if flags else ['Flags: []']) + [   # a bare 'Flags:' is null to Spriggit
        'FalloffExponent: 1', 'FOV: 90', 'NearClip: 1.1689', 'FlickerPeriod: 1', 'FlickerIntensityAmplitude: 0.25',
        'FlickerMovementAmplitude: 1', 'FadeValue: ' + repr(float(fade))]
    return lines


def effect_shader():
    s = read(os.path.join(REF, 'Skyrim', 'EffectShaders', 'GhostFXShaderNew - 0D2057_Skyrim.esm.yaml'))
    s = re.sub(r'^FormKey: .*$', 'FormKey: ' + fk(ID_AURA_SHADER), s, count=1, flags=re.M)
    s = re.sub(r'^EditorID: .*$', 'EditorID: ZFW_LB_AuraShader', s, count=1, flags=re.M)
    for key, val in (('FillColorKey1', '#003A2A12'), ('FillColorKey2', '#002E2010'), ('EdgeEffectColor', '#00FFD37A'),
                     ('ColorKey1', '#00503A1A'), ('ColorKey2', '#00634722'), ('ColorKey3', '#00302010')):
        s, k = re.subn(r"^%s: '#00[0-9A-F]{6}'$" % key, "%s: '%s'" % (key, val), s, flags=re.M)
        assert k == 1, key
    s, k = re.subn(r'^- MembraneGrayscaleColor\n- MembraneGrayscaleAlpha\n', '', s, flags=re.M)   # the colour keys, not the blue palette
    assert k == 1
    for key, val in (('FillFullAlphaRatio', '0.5'), ('FillPersistentAlphaRatio', '0.5'), ('EdgeEffectAlphaPulseAmplitude', '0.4'),
                     ('ParticleFullBirthRatio', '90'), ('ParticlePeristentCount', '90')):   # 2026-11-20: visible in the fog (were 0.1 / 0.1 / 0.25 / 40 / 40)
        s, k = re.subn(r'^%s: [-0-9.]+$' % key, '%s: %s' % (key, val), s, flags=re.M)
        assert k == 1, key
    return s.rstrip('\n').split('\n')


def mgef(local, edid, name, av, desc='', timed=None, flags=('Recover', 'NoDuration'), archetype=None, extra=()):
    lines = ['FormKey: ' + fk(local), 'EditorID: ' + edid, 'Name:', '  TargetLanguage: English', '  Value: ' + quoted(name),
             'MenuDisplayObject: ' + MENU_OBJECT, 'Flags:'] + ['- ' + f for f in flags]
    if archetype:
        lines += archetype
    else:
        lines += ['Archetype:', '  MutagenObjectType: MagicEffectPeakValueModArchetype', '  ActorValue: ' + av]
    if timed:
        lines += ['CastType: FireAndForget', 'TargetType: TargetActor']
    lines += list(extra)
    lines += ['SkillUsageMultiplier: 1', 'DualCastScale: 1', 'CastingSoundLevel: Silent', 'Sounds: []', 'Description:',
              '  TargetLanguage: English', '  Value: ' + quoted(desc)]
    return lines


def comet_spell():
    """Esara's Rupture Comet (2026-12-08): Supernova's _SS_BigExpSpell 000810 copied verbatim from its serialization, only the
    FormKey, EditorID and the fire effect's Magnitude (240 -> COMET_MAGNITUDE) changed; effects, flags, cast and target types
    stay the pack's, so the look (projectile, explosion, ground fire) is Kittytail's. Needs Supernova.esl as a master."""
    src = read(os.path.join(SNV_REF, 'Spells', '_SS_BigExpSpell - 000810_%s.yaml' % SUPERNOVA))
    assert src.count('FormKey: 000810:' + SUPERNOVA) == 1 and src.count('EditorID: _SS_BigExpSpell') == 1, 'Rupture Comet source'
    assert src.count('BaseEffect: 000801:' + SUPERNOVA) == 1 and src.count('    Magnitude: 240\n') == 1, 'Rupture Comet magnitude'
    out = src.replace('FormKey: 000810:' + SUPERNOVA, 'FormKey: ' + fk(ID_COMET_SPEL))
    out = out.replace('EditorID: _SS_BigExpSpell', 'EditorID: ZFW_LB_RuptureComet')
    out = out.replace('    Magnitude: 240\n', '    Magnitude: %d\n' % COMET_MAGNITUDE)
    return out.rstrip('\n').split('\n')


def temper_perk():
    """Hidden perk: Mod Spell Magnitude x SPELL_TEMPER when the spell lacks the ZFW_LB_Mechanic keyword (tab 1, the spell)
    and the target is the player, a teammate or a commanded actor (tab 2). Shape: Enemy Threat's ZET_BossPerk."""
    def cond(data, value, or_flag=False):
        out = ['    - MutagenObjectType: ConditionFloat']
        if or_flag:
            out += ['      Flags:', '      - OR']
        out += ['      Data:'] + ['        ' + d for d in data] + ['      ComparisonValue: %d' % value]
        return out
    lines = ['FormKey: ' + fk(ID_TEMPER_PERK), 'EditorID: ZFW_LB_SpellTemper', 'SkyrimMajorRecordFlags:', '- NotPlayable',
             'Name:', '  TargetLanguage: English', '  Value: ' + quoted('Lightborn Temper'),
             'Description:', '  TargetLanguage: English',
             '  Value: ' + quoted('The fog holds back a dead god: every spell a Lightborn casts at you or your allies lands at %d%% of its strength (%d%% with the boss bonus).'
                                 % (int(round(SPELL_TEMPER * 100)), int(round(SPELL_TEMPER_TOTAL * 100)))),
             'NumRanks: 1', 'Hidden: True', 'Effects:', '- MutagenObjectType: PerkEntryPointModifyValue', '  Conditions:',
             '  - RunOnTabIndex: 1', '    Conditions:']
    lines += cond(['MutagenObjectType: EPMagic_SpellHasKeywordConditionData', 'Keyword: ' + fk(ID_MECHANIC_KYWD)], 0)
    lines += ['  - RunOnTabIndex: 2', '    Conditions:']
    lines += cond(['MutagenObjectType: GetIsIDConditionData', 'Object: 000007' + SK], 1, True)
    lines += cond(['MutagenObjectType: GetPlayerTeammateConditionData'], 1, True)
    lines += cond(['MutagenObjectType: IsCommandedActorConditionData'], 1)
    lines += ['  EntryPoint: ModSpellMagnitude', '  PerkConditionTabCount: 3', '  Modification: Multiply', '  Value: ' + repr(float(SPELL_TEMPER))]
    return lines


def spell(local, edid, name, desc, effects, ability=True, cost=0, target='TargetActor', flags=('IgnoreResistance', 'NoAbsorbOrReflect')):
    lines = ['FormKey: ' + fk(local), 'EditorID: ' + edid, 'Name:', '  TargetLanguage: English', '  Value: ' + quoted(name),
             'MenuDisplayObject: ' + MENU_OBJECT, 'EquipmentType: ' + EQUIP_TYPE_BOTH, 'Description:', '  TargetLanguage: English',
             '  Value: ' + quoted(desc), 'BaseCost: %d' % cost]
    if ability:
        lines += ['Type: Ability', 'ChargeTime: 0.5']
    else:
        lines += (['Flags:'] + ['- ' + f for f in flags] if flags else ['Flags: []']) + ['Type: Spell', 'ChargeTime: 0.5', 'CastType: FireAndForget',
                  'TargetType: ' + target, 'Range: 9999']
    lines += ['Effects:']
    for key, mag, dur in effects:
        lines += ['- BaseEffect: ' + key, '  Data:', '    Magnitude: ' + repr(float(mag))]
        if dur:
            lines += ['    Duration: %d' % dur]
    return lines


def spore_bolt_mgef():
    """Morala's Spore Burst effect: Enderal's Myrad poison ball (_00E_VoiceMyradPoisonBall 149754: an aimed FireAndForget
    projectile 149753 with explosion 0A036F, poison Health damage over its duration, PoisonResist) copied under our FormKey with
    the Mechanic keyword, so the spell temper perk (x0.192 at the player) leaves it whole; the localized Name/Description
    blocks of the Skyrim.esm record become plain ones (our plugin is not localized)."""
    src = os.path.join(REF, 'Skyrim', 'MagicEffects', '_00E_VoiceMyradPoisonBall - 149754_Skyrim.esm.yaml')
    if not os.path.isfile(src):
        src = os.path.join(ROOT, 'reference', 'base', 'Skyrim', 'MagicEffects', '_00E_VoiceMyradPoisonBall - 149754_Skyrim.esm.yaml')
    s = read(src)
    s = re.sub(r'^FormKey: .*$', 'FormKey: ' + fk(ID_SPOREBOLT_MGEF), s, count=1, flags=re.M)
    s = re.sub(r'^EditorID: .*$', 'EditorID: ZFW_LB_SporeBurst', s, count=1, flags=re.M)
    s, k = re.subn(r'^Name:\n(?:  .*\n)+', 'Name:\n  TargetLanguage: English\n  Value: ' + quoted('Spore Burst') + '\n', s, count=1, flags=re.M)
    assert k == 1, 'Name'
    s, k = re.subn(r'^Description:\n(?:  .*\n)+', 'Description:\n  TargetLanguage: English\n  Value: ' + quoted("Morala's spores burst in the target: <mag> poison damage a second for <dur> seconds.") + '\n', s, count=1, flags=re.M)
    assert k == 1, 'Description'
    s, k = re.subn(r'^Keywords:\n', 'Keywords:\n- ' + fk(ID_MECHANIC_KYWD) + '\n', s, count=1, flags=re.M)
    assert k == 1, 'Keywords'
    assert chr(10) + '  Values:' not in s, 'a localized block left'
    return s.rstrip('\n').split('\n')


def music_type(local, edid, tracks, priority=23, ducks=True, fade=6):
    """Defaults = the shape of _00E_Music_Combat_Epic_NoCond 046F7B (the scripted epic type: cuts in at once, loops, ducks
    the track under it 30 dB, fades out over 6 s) on its tracks (one, or a list CycleTracks plays in order); priority 23
    beats the generic combat music (65; No Combat Music's 100), the wood's Dead Forest atmosphere (95) and Combat_Epic's
    own 56. ducks=False, fade=0, priority 25 = FS's arena type 043BC7 (the boss type outranks it while both are on the
    stack)."""
    if isinstance(tracks, str):
        tracks = [tracks]
    lines = ['FormKey: ' + fk(local), 'EditorID: ' + edid, 'Flags:', '- AbruptTransition', '- CycleTracks']
    if ducks:
        lines += ['- DucksCurrentTrack']
    lines += ['Data:', '  Priority: %d' % priority]
    if ducks:
        lines += ['  DuckingDecibel: 30']
    return lines + ['FadeDuration: %d' % fade, 'Tracks:'] + ['- ' + k for k in tracks]


def music_track(local, edid, filename):
    """A single-track MUST on one of our xwm files (the shape of Enderal's _00E_Battle_Epic_Prophet_NoCond 046F7A: no condition,
    the type that holds it decides when it plays). Enderal's own music is xWMA; tools/09 writes the file."""
    return ['FormKey: ' + fk(local), 'EditorID: ' + edid, 'Type: SingleTrack', 'TrackFilename: data\\' + MUSIC_FOLDER + '\\' + filename]


def formlist(local, edid, items):
    return ['FormKey: ' + fk(local), 'EditorID: ' + edid, 'Items:'] + ['- ' + k for k in items]


def face_race(face_key):
    """The race of the Enderal NPC a Lightborn's face comes from (base 2.1.4.4): the Traits template hands it on at load."""
    local = face_key.split(':', 1)[0]
    hits = glob.glob(os.path.join(REF, 'Skyrim', 'Npcs', '* - %s_Skyrim.esm.yaml' % local))
    assert len(hits) == 1, (face_key, hits)
    m = re.search(r'^Race: (\S+)$', read(hits[0]), re.M)
    assert m, hits[0]
    return m.group(1)


def race_copy(local, orig_key):
    """RACE ZFW_LB_Race_<original>: the original's winning record (RACE_WINNERS, last-loading first) verbatim, not Playable, with
    NoKnockdowns and ArmorRace = DefaultRace 000019 (the primary race of every Dread Sovereign and vanilla skin addon: armor and
    body fit through the parent). Head data, tint masks and presets are the original's, so the template's face reads the same.
    Every reference must be Skyrim.esm / Update.esm / FS (asserted). Returns (lines, original EditorID)."""
    orig_local = orig_key.split(':', 1)[0]
    src = None
    for folder in RACE_WINNERS:
        hits = glob.glob(os.path.join(folder, '* - %s_Skyrim.esm.yaml' % orig_local))
        if hits:
            assert len(hits) == 1, hits
            src = hits[0]
            break
    assert src, orig_key
    s = read(src)
    edid = re.search(r'^EditorID: (\S+)$', s, re.M).group(1)
    s, k = re.subn(r'^FormKey: .*$', 'FormKey: ' + fk(local), s, count=1, flags=re.M)
    assert k == 1, src
    s, k = re.subn(r'^EditorID: .*$', 'EditorID: ZFW_LB_Race_' + edid, s, count=1, flags=re.M)
    assert k == 1, src
    flags = list(re.finditer(r'^Flags:\n((?:- \S+\n)+)', s, re.M))          # the race data flags: the one top-level Flags: list
    assert len(flags) == 1, (src, len(flags))
    block = flags[0].group(1)
    assert 'NoKnockdowns' not in block and 'FaceGenHead' in block, (src, block)
    kept = [l for l in block.rstrip('\n').split('\n') if l != '- Playable']
    s = s[:flags[0].start(1)] + ''.join(l + '\n' for l in kept) + '- NoKnockdowns\n' + s[flags[0].end(1):]
    assert not re.search(r'^ArmorRace:', s, re.M), src                       # none of the four has one; Spriggit writes it last
    s = s.rstrip('\n') + '\nArmorRace: 000019' + SK + '\n'
    masters = set(re.findall(r'[0-9A-F]{6}:(.+?\.es[mpl])\b', s))
    assert masters <= set(RACE_MASTERS) | {PLUGIN}, (src, masters - set(RACE_MASTERS) - {PLUGIN})   # + the copy's own FormKey
    return s.rstrip('\n').split('\n'), edid


def activator(local, edid, name, script, model, bounds, activate=None):
    lines = ['FormKey: ' + fk(local), 'EditorID: ' + edid, 'VirtualMachineAdapter:', '  Scripts:', '  - Name: ' + script,
             '    Properties:'] + obj('Arena', fk(ID_QUEST)) + [
             'ObjectBounds:', '  First: %s' % bounds[0], '  Second: %s' % bounds[1],
             'Name:', '  TargetLanguage: English', '  Value: ' + quoted(name),
             'Model:', '  File: ' + model, '  Data: 0x020000000000000000000000']
    if activate:
        lines += ['ActivateTextOverride:', '  TargetLanguage: English', '  Value: ' + quoted(activate)]   # the crosshair verb (RNAM)
    return lines + ['Flags: []']


def combat_style(local, edid, src, scores):
    """The source style with its four equipment weights replaced: (melee, magic, ranged, staff). The combat AI scores
    each weapon and spell it holds and multiplies by its kind's weight, so the ratio decides what it draws; a lone
    magic weight over the source's melee (csHumanBoss2H 1, csSpellsword 10) had Tyr spamming spells (2026-11-28)."""
    s = read(glob.glob(os.path.join(REF, 'Skyrim', 'CombatStyles', '%s - %s_Skyrim.esm.yaml' % (src, STYLE_SRC[src])))[0])
    s = re.sub(r'^FormKey: .*$', 'FormKey: ' + fk(local), s, count=1, flags=re.M)
    s = re.sub(r'^EditorID: .*$', 'EditorID: ' + edid, s, count=1, flags=re.M)
    for kind, value in zip(('Melee', 'Magic', 'Ranged', 'Staff'), scores):
        s, k = re.subn(r'^EquipmentScoreMult%s: .*$' % kind, 'EquipmentScoreMult%s: %s' % (kind, value), s, flags=re.M)
        assert k == 1, kind
    # relentless: the vanilla boss styles attack at half weight (OffensiveMult 0.5), circle and fall back a little and duel
    for field, value in AGGRESSIVE.items():
        if src == 'csHumanMissile' and field in ARCHER_KEEPS:
            continue
        s, k = re.subn(r'^(\s*)%s: .*$' % field, lambda m: '%s%s: %s' % (m.group(1), field, value), s, flags=re.M)
        assert k == 1, (edid, field)
    s, k = re.subn(r'^Flags:\n- Dueling$', 'Flags: []', s, flags=re.M)
    assert k == 1, (edid, 'Dueling')
    return s.rstrip('\n').split('\n')


def weapon(local, src, name, damage, ench_local, charge, desc):
    f = glob.glob(os.path.join(EGO, 'Weapons', src + '_*.yaml'))
    assert len(f) == 1, src
    s = read(f[0])
    s = re.sub(r'^FormKey: .*$', 'FormKey: ' + fk(local), s, count=1, flags=re.M)
    s = re.sub(r'^EditorID: .*$', 'EditorID: ZFW_LB_Weapon_' + re.sub(r'[^A-Za-z]', '', name), s, count=1, flags=re.M)
    s = re.sub(r'^VirtualMachineAdapter:\n(?:  .*\n)+', '', s, count=1, flags=re.M)
    s, k = re.subn(r'^Name:\n(?:  .*\n)+', 'Name:\n  TargetLanguage: English\n  Value: %s\n' % quoted(name), s, count=1, flags=re.M)
    assert k == 1, src                               # EGO's own records carry Value:, Skyrim.esm/FS overrides a Values: list
    s, k = re.subn(r'^(BasicStats:\n  Value: .*\n  Weight: .*\n  Damage: )\d+$', lambda m: m.group(1) + str(damage), s, flags=re.M)
    assert k == 1, src                               # (Critical: has a Damage: of its own)
    s = re.sub(r'^ObjectEffect: .*\n', '', s, flags=re.M)
    s = re.sub(r'^EnchantmentAmount: .*\n', '', s, flags=re.M)
    s = re.sub(r'^Description:\n(?:  .*\n)+', '', s, count=1, flags=re.M)
    assert (chr(10) + '  Values:') not in s, src + ': a localized block left'
    if ench_local.startswith('own:'):
        ench_key = fk(int(ench_local[4:], 16))              # one of ours (Last Rite's ZFW_LB_LastRite, 2026-12-08 night)
    else:
        ench_key = ego_key('ObjectEffects', ench_local)
    s = s.replace('\nModel:\n', '\nObjectEffect: %s\nEnchantmentAmount: %d\nDescription:\n  TargetLanguage: English\n  Value: %s\nModel:\n'
                  % (ench_key, charge, quoted(desc)), 1)
    assert 'ObjectEffect:' in s
    kept = []
    for line in s.rstrip('\n').split('\n'):
        if ':Enderal SE - Gameplay Overhaul.esp' in line:          # an EGO-only form would master EGO
            if line.startswith('FirstPersonModel: ') or line.startswith('- '):
                continue                                          # EGO's 1st-person static / keyword: not needed on an NPC's weapon
            raise AssertionError('%s: EGO-only reference %s' % (src, line.strip()))
        kept.append(line)
    return kept


def npc(local, edid, lb, kind, double=False):
    name = lb['name'] if not double else lb['name']
    health = lb['health'] if not double else lb['health'] // 5
    lines = ['FormKey: ' + fk(local), 'EditorID: ' + edid]
    if not double:
        lines += ['VirtualMachineAdapter:', '  Scripts:', '  - Name: ZFW_LightbornScript', '    Properties:'] + obj('Arena', fk(ID_QUEST)) + intprop('Kind', kind)
    lines += ['ObjectBounds:', '  First: -22, -14, 0', '  Second: 22, 14, 128',
              'Configuration:', '  Flags:', '  - Unique', '  MagickaOffset: %d' % lb['magicka'], '  StaminaOffset: %d' % lb['stamina'],
              '  Level:', '    MutagenObjectType: NpcLevel', '    Level: %d' % lb['level'], '  SpeedMultiplier: 100', '  DispositionBase: 35',
              '  HealthOffset: %d' % health, '  TemplateFlags:', '  - Traits',
              'Template: ' + lb['face'], 'Race: ' + (lb['race_copy'] if not double else '013744' + SK), 'AttackRace: 013744' + SK]
    if not double:
        lines += ['ActorEffect:', '- ' + fk(ID_AB_LIGHTBORN), '- ' + fk(ID_GLOW_SPEL0 + kind), '- ' + fk(ID_NOSTAGGER_SPEL)]   # + the god's own constant light + the stagger lockout keyword (2026-12-08 night)
    else:
        lines += ['ActorEffect:', '- 0D2056' + SK]                     # GhostAbilityNew: the doubles are see-through
    lines += ['Perks:', '- Perk: ' + fk(ID_TEMPER_PERK), '  Rank: 1']   # the spell temper: x SPELL_TEMPER on every spell at the player
    if not double:
        lines += ['- Perk: ' + fk(ID_NOSTAGGER_PERK), '  Rank: 1']   # stagger immunity: no poise damage (2026-12-08 night); the doubles stagger
    if not double:
        lines += ['Keywords:', '- ' + BOSS_KYWD]                      # the boss tag; the double has none: no boss bar, no boss perk - another tell
    if lb.get('items'):
        lines += ['Items:']
        for key, count in lb['items']:
            lines += ['- Item:', '    Item: ' + key, '    Count: %d' % count]
    lines += ['AIData:', '  Aggression: Aggressive', '  Confidence: Foolhardy', '  EnergyLevel: 50', '  Mood: Neutral',
              '  Assistance: HelpsNobody', '  AggroRadiusBehavior: False', '  Warn: 0', '  WarnOrAttack: 0', '  Attack: 0',
              'Packages:', '- ' + SPAWN_PACKAGE, 'Class: ' + lb['cls'], 'Name:', '  TargetLanguage: English', '  Value: ' + quoted(name),
              'PlayerSkills:', '  SkillValues:']
    for sk in ('OneHanded', 'TwoHanded', 'Archery', 'Block', 'Smithing', 'HeavyArmor', 'LightArmor', 'Pickpocket', 'Lockpicking', 'Sneak',
               'Alchemy', 'Speech', 'Alteration', 'Conjuration', 'Destruction', 'Illusion', 'Restoration', 'Enchanting'):
        lines += ['  - Key: ' + sk, '    Value: 100']
    lines += ['  SkillOffsets:']
    for sk in ('OneHanded', 'TwoHanded', 'Archery', 'Block', 'Smithing', 'HeavyArmor', 'LightArmor', 'Pickpocket', 'Lockpicking', 'Sneak',
               'Alchemy', 'Speech', 'Alteration', 'Conjuration', 'Destruction', 'Illusion', 'Restoration', 'Enchanting'):
        lines += ['  - Key: ' + sk, '    Value: 0']
    lines += ['  Health: 500', '  Magicka: 500', '  Stamina: 400', '  GearedUpWeapons: 1',
              'CombatStyle: ' + fk(ID_STYLE0 + kind), 'NAM5: 255', 'Height: 1', 'Weight: 50', 'SoundLevel: Normal']
    return lines


def topic(local, edid, category, subtype, subtype_name):
    return ['FormKey: ' + fk(local), 'EditorID: ' + edid, 'Name:', '  TargetLanguage: English', '  Value: ' + edid,
            'Quest: ' + fk(ID_QUEST), 'Category: ' + category, 'Subtype: ' + subtype, 'SubtypeName: ' + subtype_name]


def info(local, edid, text, speaker, flags=(), previous=None, gate=None):
    out = ['FormKey: ' + fk(local), 'EditorID: ' + edid]
    out += (['Flags:', '  Flags:'] + ['  - ' + f for f in flags]) if flags else ['Flags: {}']
    out += ['PreviousDialog: ' + (fk(previous) if previous else 'Null'), 'FavorLevel: None', 'Responses:',
            '- EmotionValue: 50', '  ResponseNumber: 1', '  Unknown2: 0x000000', '  Flags:', '  - UseEmotionAnimation',
            '  Unknown3: 0x000000', '  Text:', '    TargetLanguage: English', '    Value: ' + quoted(text), "  ScriptNotes: ''", "  Edits: ''",
            'Conditions:', '- MutagenObjectType: ConditionFloat', '  Data:', '    MutagenObjectType: GetIsIDConditionData',
            '    Object: ' + speaker, '  ComparisonValue: 1']
    if gate is not None:
        out += ['- MutagenObjectType: ConditionFloat', '  Data:', '    MutagenObjectType: GetGlobalValueConditionData',
                '    Global: ' + fk(ID_SAYGATE), '  ComparisonValue: %d' % gate]
    return out


def gear_block():
    """The Papyrus between the markers in ZFW_ArenaQuest.psc: armour, weapons and spells per kind, by plugin + FormID."""
    out = ['Function LightbornGear(Int aiKind, Actor akActor)',
           '\t{GENERATED by tools/07 from LIGHTBORN: what each Lightborn wears, wields and casts, by plugin file and',
           '\t FormID (nothing mastered). Wear/Arm/Learn skip a missing plugin; Learn falls back on an Enderal spell.}']
    for kind, lb in enumerate(LIGHTBORN):
        out.append(('\tIf aiKind == %d' if kind == 0 else '\tElseIf aiKind == %d') % kind)
        family, colour, pieces = lb['armour']
        table = (TYRANT if family == 'tyrant' else SOVEREIGN)[colour]
        for piece in pieces:
            out.append('\t\tWear(akActor, "%s", 0x%X)   ; %s %s %s' % (DREAD, table[piece], family, colour, piece))
        src, which = lb['weapon']
        if src == 'mod':
            out.append('\t\tArm(akActor, "%s", 0x%X, 1)' % (DREAD, which))
        else:
            out.append('\t\tArm(akActor, PLUGIN_FILE, 0x%X, 1)   ; %s' % (ID_WEAPON0 + which, OWN_WEAPONS[which][1]))
        if lb.get('shield'):
            out.append('\t\tWear(akActor, "%s", 0x%X)   ; shield' % (lb['shield'].split(':')[1], int(lb['shield'].split(':')[0], 16)))
        if lb.get('pistol'):
            out.append('\t\tArm(akActor, "%s", 0x838, 2)   ; Flintlock Pistol, left hand' % FLINTLOCK_PACK)
            out.append('\t\tGive(akActor, "%s", 0x800, 60)   ; bullets' % FLINTLOCK)
        if lb.get('ai_spells', True):
            for file, local, fallback in lb['spells']:
                out.append('\t\tLearn(akActor, "%s", 0x%X, "%s", 0x%X)' % (file, local, FSF, fallback))   # the fallbacks are FS records
    out += ['\tEndIf', 'EndFunction', '',
            'Spell Function LightbornBolt(Int aiKind)',
            "\t{GENERATED by tools/07 from LIGHTBORN (bolt): the spell a kind's script throws itself (ZFW_LightbornScript.BoltTick),",
            '\t its AI learning no spell (ai_spells False). None for the other kinds. By plugin file and FormID, Enderal fallback.}']
    first = True
    for kind, lb in enumerate(LIGHTBORN):
        if not lb.get('bolt'):
            continue
        file, local, fallback = lb['bolt']
        out.append(('\tIf aiKind == %d' if first else '\tElseIf aiKind == %d') % kind)
        out.append('\t\tReturn SpellOf("%s", 0x%X, "%s", 0x%X)' % (file, local, FSF, fallback))
        first = False
    if not first:
        out.append('\tEndIf')
    out += ['\tReturn None', 'EndFunction', '',
            'Function LightbornUnlearn(Int aiKind, Actor akActor)',
            "\t{GENERATED by tools/07 from LIGHTBORN (unlearn): spells a kind's AI no longer holds, taken off a god loaded from an",
            "\t older save (ZFW_LightbornScript's first tick). 2026-11-29: Morala's Boon VI and Flash Heal; her healing is the growths' alone.}"]
    first = True
    for kind, lb in enumerate(LIGHTBORN):
        if not lb.get('unlearn'):
            continue
        out.append(('\tIf aiKind == %d' if first else '\tElseIf aiKind == %d') % kind)
        for file, local in lb['unlearn']:
            out.append('\t\tUnlearn(akActor, "%s", 0x%X)' % (file, local))
        first = False
    if not first:
        out.append('\tEndIf')
    out += ['EndFunction', '',
            'Function AbilityBanner(String asKey)',
            "\t{GENERATED by tools/07 from ABILITY_BANNERS: the large wave-style text for a Lightborn ability, by key (ShowAbility on",
            "\t objective OBJ_ABILITY0 + n).}"]
    for n, (key, _text) in enumerate(ABILITY_BANNERS):
        out.append(('\tIf asKey == "%s"' if n == 0 else '\tElseIf asKey == "%s"') % key)
        out.append('\t\tShowAbility(%d)' % (OBJ_ABILITY0 + n))
    out += ['\tElse', '\t\tDebug.Trace("ZFW: no banner for " + asKey)', '\tEndIf', 'EndFunction']
    return out


def patch_script(block):
    s = read(PSC)
    begin, end = '; === LIGHTBORN GEAR (generated by tools/07) BEGIN ===', '; === LIGHTBORN GEAR END ==='
    assert s.count(begin) == 1 and s.count(end) == 1, 'markers in ZFW_ArenaQuest.psc'
    head, rest = s.split(begin)
    _, tail = rest.split(end)
    s = head + begin + '\n' + '\n'.join(block) + '\n' + end + tail
    open(PSC, 'wb').write(s.encode('utf-8'))


def patch_quest(dark_list):
    path = os.path.join(OUT, 'Quests', 'ZFW_Arena - %06X_%s.yaml' % (ID_QUEST, PLUGIN))
    q = read(path)
    assert 'Name: LanternPost' not in q and 'Priority: 80' not in q, 'the quest already carries the Lightborn patch: rerun tools/02 first'
    props = obj('LanternPost', fk(ID_LANTERN)) + obj('Darkness', fk(ID_DARK_LIST)) + obj('Lightborn', fk(ID_LB_LIST))
    props += obj('Blessings', fk(ID_BLESS_LIST)) + obj('SayGate', fk(ID_SAYGATE)) + obj('TopicArrive', fk(ID_TOPIC0)) + obj('TopicWounded', fk(ID_TOPIC0 + 1))
    # ManifestSound is a Sound property: SOUN NPCDragonPriestCoffinAppearxxxxxxxx 02095F (wraps SNDR 03F869; the SNDR
    # itself 'is not the right type' for a Sound property, Papyrus log 2026-11-20, and Play() aborted on None)
    props += obj('ManifestShader', fk(ID_AURA_SHADER)) + obj('ManifestSound', '02095F' + SK) + obj('ManifestBurst', '0225AF' + SK)
    props += obj('ChronalDrag', fk(ID_SLOW_SPEL)) + obj('BindingChains', fk(ID_CHAINS_SPEL)) + obj('PillarWard', fk(ID_WARD_SPEL))
    props += obj('JudgementWard', fk(ID_JUDGE_WARD_SPEL)) + obj('ReflectPerk', fk(ID_REFLECT_PERK))   # Irlanda's ward (2026-12-08 evening)
    props += obj('PillarBase', fk(ID_PILLAR)) + obj('StandardBase', fk(ID_STANDARD)) + obj('StandardCloth', '0EAC23' + SK) + obj('GrowthBase', fk(ID_GROWTH)) + obj('GrowthLight', fk(ID_GROWTH_LIGHT)) + obj('MarkLight', fk(ID_MARK_LIGHT))
    props += obj('SaldrinDouble', fk(ID_DOUBLE)) + obj('SpectralWarrior', '107183' + SK) + obj('SpectralArcher', '04807E' + SK) + obj('SpectralChampion', '0B631B' + SK) + obj('WoodElemental', '11AAC6' + SK)   # _26E_ForestElemental, Morala's grove (2026-11-29 evening)
    props += obj('WoodStone', fk(STONE_REF))   # the exit stone's beacon stands on it (2026-11-29 evening)
    props += obj('FutureStrike', '03BC85' + SK) + obj('UnstableBlast', '13C22B' + SK) + obj('RemembranceEffect', fk(ID_MGEF0 + EFFECT_ORDER.index('Remembrance')))
    props += obj('GhostAbility', '0D2056' + SK) + obj('StaggerSpell', '01E8E7' + FS)     # GhostAbilityNew; _00E_FS_PsionicPushStaggerSP
    props += obj('LightbornMusic', fk(ID_LB_MUSIC)) + obj('WaveMusic', fk(ID_LB_MUSIC_WAVE))
    marker = "\n  FileName: ''\n  Aliases:\n"
    assert q.count(marker) == 1
    q = q.replace(marker, '\n' + '\n'.join(props) + marker, 1)
    q, k = re.subn(r'^Type: Misc$', 'Type: Misc\nPriority: 80', q, flags=re.M)
    assert k == 1
    objectives = []
    for kind, lb in enumerate(LIGHTBORN):
        objectives += ['- Index: %d' % (OBJ_LB0 + kind), '  Flags: []', '  DisplayText:', '    TargetLanguage: English',
                       '    Value: ' + quoted('Wave <Global=ZFW_CurrentWave>: the fog takes the shape of %s, %s.' % (lb['name'], lb['title'])), '  Targets: []']
    for n, (key, text) in enumerate(ABILITY_BANNERS):   # the abilities' banners (2026-11-29)
        objectives += ['- Index: %d' % (OBJ_ABILITY0 + n), '  Flags: []', '  DisplayText:', '    TargetLanguage: English',
                       '    Value: ' + quoted(text), '  Targets: []']
    marker = '\nAliases:\n- ID: 0\n'
    assert q.count(marker) == 1
    q = q.replace(marker, '\n' + '\n'.join(objectives) + marker, 1)
    write(path, q.rstrip('\n').split('\n'))


def truehud_ini():
    """TrueHUD's boss recognition (curator 2026-11-28: 'tag the Lightborn as Bosses with Boss health bars'): TrueHUD.dll reads every
    .ini in SKSE/Plugins/TrueHUD/ (the list's two TrueHUD_base.ini copies are the same shape); an NPC line = plugin file + the
    record's local FormID. Shipped from src/FogWood/data (manifest 'files'), deployed into Patch Collection beside the esp."""
    lines = ['; Zenderal - Fog Wood (generated by src/FogWood/tools/07-build-lightborn.py, 2026-11-28): TrueHUD boss recognition for the',
             '; seven Lightborn. TrueHUD reads every .ini in SKSE/Plugins/TrueHUD/; the NPC key takes the plugin file and the record\'s',
             '; local FormID. The double (0x%04X) is left out on purpose: only the true Saldrin has a bar.' % ID_DOUBLE,
             '[BossRecognition]']
    for kind, lb in enumerate(LIGHTBORN):
        lines.append('NPC = %s:0x%06X ; %s, %s' % (PLUGIN, ID_NPC0 + kind, lb['name'], lb['title']))
    return lines


def main():
    assert os.path.isfile(os.path.join(OUT, 'Quests', 'ZFW_Arena - %06X_%s.yaml' % (ID_QUEST, PLUGIN))), 'run tools/02 first'
    clean_outputs()
    dark = weathers()
    write(os.path.join(OUT, 'FormLists', 'ZFW_LB_Darkness - %06X_%s.yaml' % (ID_DARK_LIST, PLUGIN)), formlist(ID_DARK_LIST, 'ZFW_LB_Darkness', dark))
    write(os.path.join(OUT, 'Lights', 'ZFW_LanternPost - %06X_%s.yaml' % (ID_LANTERN, PLUGIN)),
          light(ID_LANTERN, 'ZFW_LanternPost', 1100, '#00FFC27A', ['Flicker'], model=r'Architecture\Riften\RTLampPost01.nif',
                bounds=('-16, -107, -44', '16, 29, 277'), name='Lantern Post', fade=1.25))   # fade 1.25 since 2026-11-28: a useful pool of light in the dark
    write(os.path.join(OUT, 'Lights', 'ZFW_LB_AuraLight - %06X_%s.yaml' % (ID_AURA_LIGHT, PLUGIN)),
          light(ID_AURA_LIGHT, 'ZFW_LB_AuraLight', 320, '#00FFD080', ['Flicker']))
    write(os.path.join(OUT, 'Lights', 'ZFW_LB_MarkLight - %06X_%s.yaml' % (ID_MARK_LIGHT, PLUGIN)),
          light(ID_MARK_LIGHT, 'ZFW_LB_MarkLight', 420, '#0070D8FF', ['Pulse']))
    write(os.path.join(OUT, 'Lights', 'ZFW_LB_GrowthLight - %06X_%s.yaml' % (ID_GROWTH_LIGHT, PLUGIN)),
          light(ID_GROWTH_LIGHT, 'ZFW_LB_GrowthLight', 360, MANIFEST_COLORS['Morala'], ['Pulse']))   # a growth's glow (2026-11-29)
    write(os.path.join(OUT, 'Lights', 'ZFW_StoneBeaconLight - %06X_%s.yaml' % (ID_STONE_BEACON_LIGHT, PLUGIN)),
          light(ID_STONE_BEACON_LIGHT, 'ZFW_StoneBeaconLight', 2000, '#00FFF2C8', [], fade=2.0))   # the exit stone's beacon (2026-11-29 evening)
    write(os.path.join(OUT, 'SoundMarkers', 'ZFW_LB_TimeBendIn - %06X_%s.yaml' % (ID_BEND_IN_SOUND, PLUGIN)),   # Tyr's time bend (2026-12-06)
          ['FormKey: %06X:%s' % (ID_BEND_IN_SOUND, PLUGIN), 'EditorID: ZFW_LB_TimeBendIn', 'SoundDescriptor: 0ADE24:Skyrim.esm'])
    write(os.path.join(OUT, 'EffectShaders', 'ZFW_LB_AuraShader - %06X_%s.yaml' % (ID_AURA_SHADER, PLUGIN)), effect_shader())
    # the emergence: each god's light over the spot, and the beam it descends in
    mlights = []
    for kind, lb in enumerate(LIGHTBORN):
        local = ID_MLIGHT0 + kind
        write(os.path.join(OUT, 'Lights', 'ZFW_LB_ManifestLight%s - %06X_%s.yaml' % (lb['key'], local, PLUGIN)),
              light(local, 'ZFW_LB_ManifestLight' + lb['key'], GLOW_RADIUS, MANIFEST_COLORS[lb['key']], ['Flicker'], fade=GLOW_FADE))
        mlights.append(fk(local))
    assert ID_MLIGHT0 + len(LIGHTBORN) <= ID_MLIGHT_LIST
    # the constant glow (curator 2026-11-20: 'you can't find them in the fog'): each god carries its own manifest light
    # through a Light-archetype ability, the way Enderal's LightFFSelfConstant works; the shared ability keeps the gold membrane
    for kind, lb in enumerate(LIGHTBORN):
        write(os.path.join(OUT, 'MagicEffects', 'ZFW_LB_Glow%s - %06X_%s.yaml' % (lb['key'], ID_GLOW_MGEF0 + kind, PLUGIN)),
              mgef(ID_GLOW_MGEF0 + kind, 'ZFW_LB_Glow' + lb['key'], lb['name'] + "'s Light", None, desc='The fog lights a dead god from within.',
                   archetype=['Archetype:', '  MutagenObjectType: MagicEffectLightArchetype', '  Association: ' + fk(ID_MLIGHT0 + kind)]))
        write(os.path.join(OUT, 'Spells', 'ZFW_LB_AbGlow%s - %06X_%s.yaml' % (lb['key'], ID_GLOW_SPEL0 + kind, PLUGIN)),
              spell(ID_GLOW_SPEL0 + kind, 'ZFW_LB_AbGlow' + lb['key'], lb['name'] + "'s Light", 'The fog lights a dead god from within.',
                    [(fk(ID_GLOW_MGEF0 + kind), 1, 0)]))
    assert ID_GLOW_MGEF0 + len(LIGHTBORN) <= ID_GLOW_SPEL0 and ID_GLOW_SPEL0 + len(LIGHTBORN) <= ID_LB_MUSIC
    # the tracks (2026-12-07): the curator's own music, encoded by tools/09 into Patch Collection
    assert len(ID_LB_WAVE_TRACKS) == len(LB_WAVE_FILES) == len(WAVE_WAVS)
    for n, (tid, wfile) in enumerate(zip(ID_LB_WAVE_TRACKS, LB_WAVE_FILES)):
        wedid = 'ZFW_LB_WaveTrack' + ('' if n == 0 else str(n + 1))
        write(os.path.join(OUT, 'MusicTracks', '%s - %06X_%s.yaml' % (wedid, tid, PLUGIN)), music_track(tid, wedid, wfile))
    write(os.path.join(OUT, 'MusicTracks', 'ZFW_LB_BossTrack - %06X_%s.yaml' % (ID_LB_BOSS_TRACK, PLUGIN)), music_track(ID_LB_BOSS_TRACK, 'ZFW_LB_BossTrack', LB_BOSS_FILE))
    # the boss music (curator 2026-11-21): on the stack as the god starts to manifest, off when it dies (ZFW_ArenaQuest.BossMusic);
    # since 2026-12-07 night a theme per god: ZFW_LB_Music is Tyr's (and the script's fallback), kinds 1-6 get their own track + type
    assert list(THEMES) == [lb['key'] for lb in LIGHTBORN], 'THEMES is in kind order, one per Lightborn'
    assert ID_LB_THEME_TRACK0 + len(LIGHTBORN) - 1 <= ID_LB_THEME_MUSIC0 and ID_LB_THEME_MUSIC0 + len(LIGHTBORN) - 1 <= ID_LB_MUSIC_LIST
    write(os.path.join(OUT, 'MusicTypes', 'ZFW_LB_Music - %06X_%s.yaml' % (ID_LB_MUSIC, PLUGIN)), music_type(ID_LB_MUSIC, 'ZFW_LB_Music', fk(ID_LB_BOSS_TRACK)))
    themes = [fk(ID_LB_MUSIC)]
    for kind, lb in enumerate(LIGHTBORN):
        if kind == 0:
            continue
        tr, mu = ID_LB_THEME_TRACK0 + kind - 1, ID_LB_THEME_MUSIC0 + kind - 1
        write(os.path.join(OUT, 'MusicTracks', 'ZFW_LB_Track_%s - %06X_%s.yaml' % (lb['key'], tr, PLUGIN)), music_track(tr, 'ZFW_LB_Track_' + lb['key'], theme_file(lb['key'])))
        write(os.path.join(OUT, 'MusicTypes', 'ZFW_LB_Music_%s - %06X_%s.yaml' % (lb['key'], mu, PLUGIN)), music_type(mu, 'ZFW_LB_Music_' + lb['key'], fk(tr)))
        themes.append(fk(mu))
    write(os.path.join(OUT, 'FormLists', 'ZFW_LB_MusicTypes - %06X_%s.yaml' % (ID_LB_MUSIC_LIST, PLUGIN)), formlist(ID_LB_MUSIC_LIST, 'ZFW_LB_MusicTypes', themes))
    # the run's music (curator 2026-11-21): on the stack from the arrival to the run's end (ZFW_ArenaQuest.RunMusic); since 2026-12-07
    # our own tracks with no IsInCombat condition, so they play through the gaps between waves too, cycled in order
    assert ID_LB_MUSIC_WAVE == ID_LB_MUSIC + 1
    write(os.path.join(OUT, 'MusicTypes', 'ZFW_LB_MusicWave - %06X_%s.yaml' % (ID_LB_MUSIC_WAVE, PLUGIN)),
          music_type(ID_LB_MUSIC_WAVE, 'ZFW_LB_MusicWave', [fk(k) for k in ID_LB_WAVE_TRACKS], priority=25, ducks=False, fade=0))
    write(os.path.join(OUT, 'FormLists', 'ZFW_LB_ManifestLights - %06X_%s.yaml' % (ID_MLIGHT_LIST, PLUGIN)),
          formlist(ID_MLIGHT_LIST, 'ZFW_LB_ManifestLights', mlights))
    write(os.path.join(OUT, 'Activators', 'ZFW_LB_Beam - %06X_%s.yaml' % (ID_BEAM, PLUGIN)),
          ['FormKey: ' + fk(ID_BEAM), 'EditorID: ZFW_LB_Beam', 'Model:', '  File: ' + BEAM_MODEL,
           '  Data: 0x020000000000000000000000', 'Flags: []'])
    write(os.path.join(OUT, 'Globals', 'ZFW_LB_SayGate - %06X_%s.yaml' % (ID_SAYGATE, PLUGIN)),
          ['MutagenObjectType: GlobalShort', 'FormKey: ' + fk(ID_SAYGATE), 'EditorID: ZFW_LB_SayGate', 'Data: 0'])
    # effects
    for n, tag in enumerate(EFFECT_ORDER):
        edid, name, av = EFFECTS[tag]
        if av:
            write(os.path.join(OUT, 'MagicEffects', '%s - %06X_%s.yaml' % (edid, ID_MGEF0 + n, PLUGIN)), mgef(ID_MGEF0 + n, edid, name, av))
        else:
            write(os.path.join(OUT, 'MagicEffects', '%s - %06X_%s.yaml' % (edid, ID_MGEF0 + n, PLUGIN)),
                  mgef(ID_MGEF0 + n, edid, name, None, desc='Every kill in the Fog Wood restores 15% of your Health.',
                       archetype=['Archetype:', '  MutagenObjectType: MagicEffectArchetype', '  Type: Script']))
    write(os.path.join(OUT, 'MagicEffects', 'ZFW_LB_AuraEffect - %06X_%s.yaml' % (ID_AURA_FX_MGEF, PLUGIN)),
          mgef(ID_AURA_FX_MGEF, 'ZFW_LB_AuraEffect', 'Lightborn', None, desc='A shape the fog gave a dead god.',
               flags=('Recover', 'NoDuration', 'HideInUI'),
               archetype=['Archetype:', '  MutagenObjectType: MagicEffectLightArchetype', '  Association: ' + fk(ID_AURA_LIGHT)],
               extra=['HitShader: ' + fk(ID_AURA_SHADER)]))
    write(os.path.join(OUT, 'MagicEffects', 'ZFW_LB_Slow - %06X_%s.yaml' % (ID_SLOW_MGEF, PLUGIN)),
          mgef(ID_SLOW_MGEF, 'ZFW_LB_Slow', 'Held', 'SpeedMult', desc='Slowed.', timed=True, flags=('Recover', 'Detrimental', 'Hostile'),
               extra=['Keywords:', '- ' + fk(ID_MECHANIC_KYWD)]))      # exempt from the spell temper: a slow is the mechanic, not damage
    # Tyr's time bend (2026-11-28, curator: 'his time stop shouldn't affect his speed, only ours'): a spell on the player
    # alone - movement and both hands' weapon speed halved for TIMEBEND_SECONDS; the world, and Tyr, run on
    mech = ['Keywords:', '- ' + fk(ID_MECHANIC_KYWD)]
    write(os.path.join(OUT, 'MagicEffects', 'ZFW_LB_SlowHands - %06X_%s.yaml' % (ID_SLOWHANDS_MGEF, PLUGIN)),
          mgef(ID_SLOWHANDS_MGEF, 'ZFW_LB_SlowHands', 'Time Bent', 'WeaponSpeedMult', desc='Your hands move as if through water.', timed=True,
               flags=('Recover', 'Detrimental', 'Hostile'), extra=mech))
    write(os.path.join(OUT, 'MagicEffects', 'ZFW_LB_SlowLeftHand - %06X_%s.yaml' % (ID_SLOWLEFT_MGEF, PLUGIN)),
          mgef(ID_SLOWLEFT_MGEF, 'ZFW_LB_SlowLeftHand', 'Time Bent', 'LeftWeaponSpeedMultiply', desc='Your hands move as if through water.', timed=True,
               flags=('Recover', 'Detrimental', 'Hostile'), extra=mech))
    write(os.path.join(OUT, 'Spells', 'ZFW_LB_TimeBend - %06X_%s.yaml' % (ID_TIMEBEND_SPEL, PLUGIN)),
          spell(ID_TIMEBEND_SPEL, 'ZFW_LB_TimeBend', 'Time Bend', 'Tyr bends your hour: half speed, half the swing, for %d seconds.' % TIMEBEND_SECONDS,
                [(fk(ID_SLOW_MGEF), TIMEBEND_SLOW, TIMEBEND_SECONDS), (fk(ID_SLOWHANDS_MGEF), TIMEBEND_HANDS, TIMEBEND_SECONDS),
                 (fk(ID_SLOWLEFT_MGEF), TIMEBEND_HANDS, TIMEBEND_SECONDS)], ability=False))
    # the rush's shock (2026-11-28, curator: 'Rush forward like Whirlwind Sprint... feel like Gods with inhuman speed and strength'):
    # a melee god landing its rush casts it on the one it rushed (ZFW_LightbornScript.Rush); the keyword keeps it whole under the temper
    write(os.path.join(OUT, 'MagicEffects', 'ZFW_LB_RushShock - %06X_%s.yaml' % (ID_RUSHSHOCK_MGEF, PLUGIN)),
          mgef(ID_RUSHSHOCK_MGEF, 'ZFW_LB_RushShock', 'Godspeed', None, desc='A god lands beside you in a breath: you reel.', timed=True,
               flags=('Hostile', 'HideInUI', 'PowerAffectsMagnitude'),      # _00E_Spell_PsionicPushStaggerME's flags
               archetype=['Archetype:', '  MutagenObjectType: MagicEffectArchetype', '  Type: Stagger'], extra=mech))
    write(os.path.join(OUT, 'Spells', 'ZFW_LB_RushShock - %06X_%s.yaml' % (ID_RUSH_SPEL, PLUGIN)),
          spell(ID_RUSH_SPEL, 'ZFW_LB_RushShock', 'Godspeed', 'A Lightborn crosses the ground in a breath and lands beside you: you reel.',
                [(fk(ID_RUSHSHOCK_MGEF), RUSH_STAGGER, 0)], ability=False))
    write(os.path.join(OUT, 'MagicEffects', 'ZFW_LB_SporeBurst - %06X_%s.yaml' % (ID_SPOREBOLT_MGEF, PLUGIN)), spore_bolt_mgef())
    write(os.path.join(OUT, 'Spells', 'ZFW_LB_SporeBolt - %06X_%s.yaml' % (ID_SPOREBOLT_SPEL, PLUGIN)),
          spell(ID_SPOREBOLT_SPEL, 'ZFW_LB_SporeBolt', 'Spore Burst', "Morala's spores: 35 poison damage a second for 2 seconds.",
                [(fk(ID_SPOREBOLT_MGEF), 35, 2)], ability=False, target='Aimed', flags=()))   # her own bolt (2026-11-29 evening), BoltTick
    write(os.path.join(OUT, 'Keywords', 'ZFW_LB_Mechanic - %06X_%s.yaml' % (ID_MECHANIC_KYWD, PLUGIN)),
          ['FormKey: ' + fk(ID_MECHANIC_KYWD), 'EditorID: ZFW_LB_Mechanic', "Color: '#00000000'"])
    write(os.path.join(OUT, 'Perks', 'ZFW_LB_SpellTemper - %06X_%s.yaml' % (ID_TEMPER_PERK, PLUGIN)), temper_perk())
    ab = {tag: fk(ID_MGEF0 + n) for n, tag in enumerate(EFFECT_ORDER)}
    write(os.path.join(OUT, 'Spells', 'ZFW_LB_RuptureComet - %06X_%s.yaml' % (ID_COMET_SPEL, PLUGIN)), comet_spell())
    # the Lightborn's own ability: the gold aura + resistances; the pillar ward; Esara's drag; Irlanda's chains
    write(os.path.join(OUT, 'Spells', 'ZFW_LB_AbLightborn - %06X_%s.yaml' % (ID_AB_LIGHTBORN, PLUGIN)),
          spell(ID_AB_LIGHTBORN, 'ZFW_LB_AbLightborn', 'Lightborn',
                'A shape the fog gave a dead god: %d%% magic resistance, %d%% to fire, frost and shock.' % (LB_RESIST_MAGIC, LB_RESIST_ELEMENT),
                [(fk(ID_AURA_FX_MGEF), 1, 0), (ab['ResistMagic'], LB_RESIST_MAGIC, 0), (ab['ResistFire'], LB_RESIST_ELEMENT, 0),
                 (ab['ResistFrost'], LB_RESIST_ELEMENT, 0), (ab['ResistShock'], LB_RESIST_ELEMENT, 0)]))
    write(os.path.join(OUT, 'Spells', 'ZFW_LB_AbPillarWard - %06X_%s.yaml' % (ID_WARD_SPEL, PLUGIN)),
          spell(ID_WARD_SPEL, 'ZFW_LB_AbPillarWard', 'Blessing of the Pillars', 'While a blessed pillar stands, Malphas is almost beyond harm.',
                [(ab['Armor'], 600, 0), (ab['ResistMagic'], 60, 0)]))
    write(os.path.join(OUT, 'Spells', 'ZFW_LB_ChronalDrag - %06X_%s.yaml' % (ID_SLOW_SPEL, PLUGIN)),
          spell(ID_SLOW_SPEL, 'ZFW_LB_ChronalDrag', 'Chronal Drag', 'Esara slows your hour: %d%% slower for %d seconds.' % (DRAG_SLOW, DRAG_SECONDS),
                [(fk(ID_SLOW_MGEF), DRAG_SLOW, DRAG_SECONDS)], ability=False))
    # Irlanda's Ward of Judgement (2026-12-08 evening): the look of a vanilla ward (WardConcSelf50's HitEffectArt 018124) on a
    # constant ability the script adds for 10 s; the reflect itself is the Rage DLL's, keyed on the hidden perk below.
    write(os.path.join(OUT, 'MagicEffects', 'ZFW_LB_JudgementWardFX - %06X_%s.yaml' % (ID_JUDGE_WARD_MGEF, PLUGIN)),
          mgef(ID_JUDGE_WARD_MGEF, 'ZFW_LB_JudgementWardFX', 'Ward of Judgement', None, desc='Irlanda\'s ward: every wound dealt to her falls on the one who dealt it.',
               flags=('Recover', 'NoDuration', 'FXPersist'), archetype=['Archetype:', '  MutagenObjectType: MagicEffectArchetype'],
               extra=['HitEffectArt: 018124' + SK]))
    write(os.path.join(OUT, 'Spells', 'ZFW_LB_AbJudgementWard - %06X_%s.yaml' % (ID_JUDGE_WARD_SPEL, PLUGIN)),
          spell(ID_JUDGE_WARD_SPEL, 'ZFW_LB_AbJudgementWard', 'Ward of Judgement', 'Irlanda\'s ward: every wound dealt to her falls on the one who dealt it.',
                [(fk(ID_JUDGE_WARD_MGEF), 1, 0)]))
    write(os.path.join(OUT, 'Perks', 'ZFW_LB_ReflectAll - %06X_%s.yaml' % (ID_REFLECT_PERK, PLUGIN)),
          ['FormKey: ' + fk(ID_REFLECT_PERK), 'EditorID: ZFW_LB_ReflectAll', 'SkyrimMajorRecordFlags:', '- NotPlayable',
           'Name:', '  TargetLanguage: English', '  Value: ' + quoted('Ward of Judgement'),
           'Description:', '  TargetLanguage: English',
           '  Value: ' + quoted('Marker read by ZenProphecyRage.dll: every weapon hit and hostile magic Health loss on the holder is dealt to its attacker instead.'),
           'NumRanks: 1', 'Hidden: True', 'Effects: []'])
    write(os.path.join(OUT, 'Spells', 'ZFW_LB_BindingChains - %06X_%s.yaml' % (ID_CHAINS_SPEL, PLUGIN)),
          spell(ID_CHAINS_SPEL, 'ZFW_LB_BindingChains', 'Binding Chains', 'Irlanda binds you: %d%% slower for %d seconds.' % (CHAINS_SLOW, CHAINS_SECONDS),
                [(fk(ID_SLOW_MGEF), CHAINS_SLOW, CHAINS_SECONDS)], ability=False))
    # Saldrin's Dissection (2026-12-08 night): a constant ability on the PLAYER while one of his doubles stands; its Script-archetype
    # effect runs ZFW_LB_DissectionEffect (each positive resistance damaged to a quarter every second, restored on finish), the purple
    # enchant sheen is the tell. ZFW_LightbornScript.Dissect adds and removes it; a tick outside the run or the wood takes it off.
    dissect = mgef(ID_DISSECT_MGEF, 'ZFW_LB_DissectionEffect', "Saldrin's Dissection", None,
                   desc='Saldrin takes your wards apart: your resistances are a quarter of themselves while one of his doubles stands.',
                   flags=('NoDuration', 'FXPersist'), archetype=['Archetype:', '  MutagenObjectType: MagicEffectArchetype', '  Type: Script'],
                   extra=['HitShader: 05D607' + SK])
    dissect[2:2] = ['VirtualMachineAdapter:', '  Scripts:', '  - Name: ZFW_LB_DissectionEffect']   # no properties (Spriggit writes none)
    write(os.path.join(OUT, 'MagicEffects', 'ZFW_LB_DissectionEffect - %06X_%s.yaml' % (ID_DISSECT_MGEF, PLUGIN)), dissect)
    write(os.path.join(OUT, 'Spells', 'ZFW_LB_AbDissection - %06X_%s.yaml' % (ID_DISSECT_SPEL, PLUGIN)),
          spell(ID_DISSECT_SPEL, 'ZFW_LB_AbDissection', "Saldrin's Dissection",
                'Saldrin takes your wards apart: your resistances are a quarter of themselves while one of his doubles stands.',
                [(fk(ID_DISSECT_MGEF), 1, 0)]))
    # stagger immunity (2026-12-08 night, curator: 'make all the Ligthborn stagger immune'): the perk zeroes every hit's poise damage
    # (Chocolate Poise Reforged reads the target's Mod Incoming Stagger), the ability's effect carries Prophecy's ZP_StaggerLockout
    # keyword, which its Stagger effects and EGO's XionStagger refuse (Enemy Threat's 5 s rule, permanent here). Masters Prophecy.
    write(os.path.join(OUT, 'Perks', 'ZFW_LB_NoStagger - %06X_%s.yaml' % (ID_NOSTAGGER_PERK, PLUGIN)),
          ['FormKey: ' + fk(ID_NOSTAGGER_PERK), 'EditorID: ZFW_LB_NoStagger', 'SkyrimMajorRecordFlags:', '- NotPlayable',
           'Name:', '  TargetLanguage: English', '  Value: ' + quoted('Lightborn Footing'),
           'Description:', '  TargetLanguage: English',
           '  Value: ' + quoted('A dead god keeps its feet: no blow breaks its poise.'),
           'NumRanks: 1', 'Hidden: True', 'Effects:', '- MutagenObjectType: PerkEntryPointModifyValue',
           '  EntryPoint: ModIncomingStagger', '  PerkConditionTabCount: 2', '  Modification: Multiply', '  Value: 0.0'])
    write(os.path.join(OUT, 'MagicEffects', 'ZFW_LB_NoStaggerEffect - %06X_%s.yaml' % (ID_NOSTAGGER_MGEF, PLUGIN)),
          mgef(ID_NOSTAGGER_MGEF, 'ZFW_LB_NoStaggerEffect', 'Lightborn Footing', None, desc='A dead god keeps its feet: no spell staggers it.',
               flags=('Recover', 'NoMagnitude', 'NoArea', 'NoDuration', 'HideInUI', 'Painless'),
               archetype=['Keywords:', '- ' + LOCKOUT_KW, 'Archetype:', '  MutagenObjectType: MagicEffectArchetype', '  Type: Script']))
    write(os.path.join(OUT, 'Spells', 'ZFW_LB_AbNoStagger - %06X_%s.yaml' % (ID_NOSTAGGER_SPEL, PLUGIN)),
          spell(ID_NOSTAGGER_SPEL, 'ZFW_LB_AbNoStagger', 'Lightborn Footing', 'A dead god keeps its feet: no spell staggers it.',
                [(fk(ID_NOSTAGGER_MGEF), 1, 0)]))
    # Erodan's Last Rite (2026-12-08 night): our enchantment on his greatsword - vanilla fire and Absorb Health effects plus this bleed,
    # whose ZFW_LB_Mechanic keyword takes the whole item out of the spell temper (the numbers are what lands).
    write(os.path.join(OUT, 'MagicEffects', 'ZFW_LB_LastRiteBleed - %06X_%s.yaml' % (ID_BLEED_MGEF, PLUGIN)),
          mgef(ID_BLEED_MGEF, 'ZFW_LB_LastRiteBleed', 'Last Rite', None,
               desc='The last rite opens you: you bleed <mag> points of Health a second for <dur> seconds.',
               flags=('Hostile', 'Detrimental', 'NoArea', 'FXPersist', 'NoDeathDispel'),
               archetype=['Keywords:', '- ' + fk(ID_MECHANIC_KYWD), 'Archetype:', '  MutagenObjectType: MagicEffectArchetype', '  ActorValue: Health'],
               extra=['CastType: FireAndForget', 'TargetType: Touch', 'HitShader: ' + BLOODY_SHADER]))
    write(os.path.join(OUT, 'ObjectEffects', 'ZFW_LB_LastRite - %06X_%s.yaml' % (ID_LASTRITE_ENCH, PLUGIN)),
          ['FormKey: ' + fk(ID_LASTRITE_ENCH), 'EditorID: ZFW_LB_LastRite', 'Name:', '  TargetLanguage: English', '  Value: ' + quoted('Last Rite'),
           'EnchantmentCost: 1', 'Flags:', '- NoAutoCalc', 'CastType: FireAndForget', 'EnchantmentAmount: 3000', 'TargetType: Touch',
           'EnchantType: Enchantment', 'Effects:',
           '- BaseEffect: 04605A' + SK, '  Data:', '    Magnitude: %d' % LASTRITE_FIRE,                  # EnchFireDamageFFContact
           '- BaseEffect: 0AA155' + SK, '  Data:', '    Magnitude: %d' % LASTRITE_ABSORB,                # EnchAbsorbHealthFFContact
           '- BaseEffect: ' + fk(ID_BLEED_MGEF), '  Data:', '    Magnitude: %d' % LASTRITE_BLEED, '    Duration: %d' % LASTRITE_BLEED_SECONDS])
    # Malphas' Blight (2026-12-08 night): the perk the player carries while he stands, through the effect's PerkToApply (a perk
    # applied by an effect sits exactly while the effect does: Enderal's _00E_Frozen_ME, Lock-On Ranged Damage), plus HealRateMult -60.
    def blight_cond(kw, or_flag):
        out = ['    - MutagenObjectType: ConditionFloat']
        if or_flag:
            out += ['      Flags:', '      - OR']
        return out + ['      Data:', '        MutagenObjectType: EPMagic_SpellHasKeywordConditionData', '        Keyword: ' + kw, '      ComparisonValue: 1']
    write(os.path.join(OUT, 'Perks', 'ZFW_LB_BlightPerk - %06X_%s.yaml' % (ID_BLIGHT_PERK, PLUGIN)),
          ['FormKey: ' + fk(ID_BLIGHT_PERK), 'EditorID: ZFW_LB_BlightPerk', 'SkyrimMajorRecordFlags:', '- NotPlayable',
           'Name:', '  TargetLanguage: English', '  Value: ' + quoted("Malphas' Blight"),
           'Description:', '  TargetLanguage: English',
           '  Value: ' + quoted('The guardian turns the light from you: every heal you receive restores %d%% of what it would.' % int(round(BLIGHT_HEAL_MULT * 100))),
           'NumRanks: 1', 'Hidden: True', 'Effects:', '- MutagenObjectType: PerkEntryPointModifyValue', '  Conditions:',
           '  - RunOnTabIndex: 1', '    Conditions:']
          + blight_cond('01CEB0' + SK, True) + blight_cond('065A31' + SK, True) + blight_cond('042503' + SK, False)
          # MagicRestoreHealth (spell heals) OR MagicAlchFortifyHealth (Enderal's Life Potions: AlchFortifyHealth 03EAF3, a timed +Health)
          # OR MagicAlchRestoreHealth (Genesungstrank / Medicine / food / Goodberry; Ambrosia carries it too, so its fever relief is cut as well)
          + ['  EntryPoint: ModIncomingSpellMagnitude', '  PerkConditionTabCount: 2', '  Modification: Multiply', '  Value: ' + repr(float(BLIGHT_HEAL_MULT))])
    blight = mgef(ID_BLIGHT_MGEF, 'ZFW_LB_BlightEffect', "Malphas' Blight", None,
                  desc='The guardian turns the light from you: your wounds close at two fifths their pace while he stands.',
                  flags=('NoMagnitude', 'NoArea', 'NoDuration', 'Painless'),
                  archetype=['Archetype:', '  MutagenObjectType: MagicEffectArchetype', '  Type: Script'],
                  extra=['PerkToApply: ' + fk(ID_BLIGHT_PERK)])   # no shader: a blood membrane for a whole fight reads as bleeding; the banner + the active effect tell
    blight[2:2] = ['VirtualMachineAdapter:', '  Scripts:', '  - Name: ZFW_LB_BlightEffect']
    write(os.path.join(OUT, 'MagicEffects', 'ZFW_LB_BlightEffect - %06X_%s.yaml' % (ID_BLIGHT_MGEF, PLUGIN)), blight)
    write(os.path.join(OUT, 'MagicEffects', 'ZFW_LB_BlightRegen - %06X_%s.yaml' % (ID_BLIGHT_REGEN_MGEF, PLUGIN)),
          mgef(ID_BLIGHT_REGEN_MGEF, 'ZFW_LB_BlightRegen', "Malphas' Blight", 'HealRateMult',
               desc='Your Health regenerates <mag>% slower while Malphas stands.', flags=('Recover', 'NoDuration', 'Detrimental', 'HideInUI')))
    write(os.path.join(OUT, 'Spells', 'ZFW_LB_AbMalphasBlight - %06X_%s.yaml' % (ID_BLIGHT_SPEL, PLUGIN)),
          spell(ID_BLIGHT_SPEL, 'ZFW_LB_AbMalphasBlight', "Malphas' Blight",
                'The guardian turns the light from you: every heal restores %d%% of what it would and your Health regenerates %d%% slower while he stands.'
                % (int(round(BLIGHT_HEAL_MULT * 100)), BLIGHT_REGEN),
                [(fk(ID_BLIGHT_MGEF), 1, 0), (fk(ID_BLIGHT_REGEN_MGEF), BLIGHT_REGEN, 0)]))
    # blessings: never granted since 2026-12-08 night (curator: 'remove the buffs the lightborn give you after killing them'); the
    # records stay so ZFW_ArenaQuest.RemoveBlessings can take an older save's off the player
    bless = []
    for kind, lb in enumerate(LIGHTBORN):
        name, desc, effects = lb['bless']
        local = ID_BLESS0 + kind
        write(os.path.join(OUT, 'Spells', 'ZFW_LB_Bless%s - %06X_%s.yaml' % (lb['key'], local, PLUGIN)),
              spell(local, 'ZFW_LB_Bless' + lb['key'], name, desc, [(ab[tag], mag, 0) for tag, mag in effects]))
        bless.append(fk(local))
    write(os.path.join(OUT, 'FormLists', 'ZFW_LB_Blessings - %06X_%s.yaml' % (ID_BLESS_LIST, PLUGIN)), formlist(ID_BLESS_LIST, 'ZFW_LB_Blessings', bless))
    # weapons, styles, NPCs
    for n, (src, name, dmg, ench, charge, desc) in enumerate(OWN_WEAPONS):
        write(os.path.join(OUT, 'Weapons', 'ZFW_LB_Weapon_%s - %06X_%s.yaml' % (re.sub(r'[^A-Za-z]', '', name), ID_WEAPON0 + n, PLUGIN)),
              weapon(ID_WEAPON0 + n, src, name, dmg, ench, charge, desc))
    arrows = glob.glob(os.path.join(EGO, 'Ammunitions', '*Aeterna*.yaml')) or glob.glob(os.path.join(EGO, 'Ammunitions', '*.yaml'))
    arrow_key = os.path.basename(sorted(arrows)[0]).split(' - ', 1)[1].rsplit('.yaml', 1)[0].replace('_', ':', 1)
    assert arrow_key.endswith((SK, FS)), arrow_key
    # knockdown immunity (curator 2026-11-28): one RACE copy per race the seven faces use; each god's record names its copy and
    # the quest script SetRace-s the placed actor onto it (the Traits template hands the original on at load)
    race_keys = {}
    race_list = []
    for lb in LIGHTBORN:
        orig = face_race(lb['face'])
        if orig not in race_keys:
            local = ID_LB_RACE0 + len(race_keys)
            assert local < ID_LB_RACE_LIST, 'more races among the faces than the block holds'
            lines, edid = race_copy(local, orig)
            write(os.path.join(OUT, 'Races', 'ZFW_LB_Race_%s - %06X_%s.yaml' % (edid, local, PLUGIN)), lines)
            race_keys[orig] = fk(local)
            print('race copy %s <- %s (%s)' % (fk(local), orig, edid))
        lb['race_copy'] = race_keys[orig]
        race_list.append(race_keys[orig])
    assert len(race_list) == len(LIGHTBORN)
    write(os.path.join(OUT, 'FormLists', 'ZFW_LB_Races - %06X_%s.yaml' % (ID_LB_RACE_LIST, PLUGIN)), formlist(ID_LB_RACE_LIST, 'ZFW_LB_Races', race_list))
    npcs = []
    for kind, lb in enumerate(LIGHTBORN):
        write(os.path.join(OUT, 'CombatStyles', 'ZFW_LB_cs%s - %06X_%s.yaml' % (lb['key'], ID_STYLE0 + kind, PLUGIN)),
              combat_style(ID_STYLE0 + kind, 'ZFW_LB_cs' + lb['key'], lb['style'], lb['scores']))
        if lb['style'] == 'csHumanMissile':
            lb['items'] = [(arrow_key, 200)]
        write(os.path.join(OUT, 'Npcs', 'ZFW_LB_%s - %06X_%s.yaml' % (lb['key'], ID_NPC0 + kind, PLUGIN)), npc(ID_NPC0 + kind, 'ZFW_LB_' + lb['key'], lb, kind))
        npcs.append(fk(ID_NPC0 + kind))
    seer = next(lb for lb in LIGHTBORN if lb['key'] == 'Saldrin')
    write(os.path.join(OUT, 'Npcs', 'ZFW_LB_SaldrinDouble - %06X_%s.yaml' % (ID_DOUBLE, PLUGIN)), npc(ID_DOUBLE, 'ZFW_LB_SaldrinDouble', seer, LIGHTBORN.index(seer), double=True))
    write(os.path.join(OUT, 'FormLists', 'ZFW_LB_Lightborn - %06X_%s.yaml' % (ID_LB_LIST, PLUGIN)), formlist(ID_LB_LIST, 'ZFW_LB_Lightborn', npcs))
    write(os.path.join(DATA, 'SKSE', 'Plugins', 'TrueHUD', 'TrueHUD_ZenderalFogWood.ini'), truehud_ini())
    # the nodes they raise
    write(os.path.join(OUT, 'Activators', 'ZFW_LB_Pillar - %06X_%s.yaml' % (ID_PILLAR, PLUGIN)),
          activator(ID_PILLAR, 'ZFW_LB_Pillar', 'Blessed Pillar', 'ZFW_LB_NodeScript',
                    r'Enderal\ForgottenStories\Architecture\AncientTemple\AncientTempleSmallPillar.nif', ('-20, -19, 0', '20, 19, 64')))
    write(os.path.join(OUT, 'Activators', 'ZFW_LB_Standard - %06X_%s.yaml' % (ID_STANDARD, PLUGIN)),
          # 2026-12-07 (curator: "make them the same asset as the War banner instead of lamp posts as its conflicting with the ones around the
          # wood"): the civil-war camp banner Enderal plants at the Nehrimese war camp (CivilWarBanner02 060165, 4 placements; 01 is the same
          # pole, 1 placement), not the farmhouse banner post, which read as one more lantern post among the wave lanterns.
          # The frame carries no cloth (the curator, 2026-12-08: 'just the post'): ZFW_LightbornScript.Raise hangs the quest's
          # StandardCloth (_00E_BannerNehrimesian 0EAC23) at CLOTH_HEIGHT on it, Prophecy's War Banner pattern
          activator(ID_STANDARD, 'ZFW_LB_Standard', "Tyr's Standard", 'ZFW_LB_NodeScript', r'Clutter\CivilWar\CivilWarBanner02.nif', ('-9, -80, 0', '17, 80, 420')))
    write(os.path.join(OUT, 'Activators', 'ZFW_LB_Growth - %06X_%s.yaml' % (ID_GROWTH, PLUGIN)),
          activator(ID_GROWTH, 'ZFW_LB_Growth', 'Spore Growth', 'ZFW_LB_NodeScript',
                    GROWTH_MESH, ('-149, -76, 7', '94, 99, 93'), activate='Tear out'))   # 2026-11-29: our re-lit copy of FS_NQ07\blackreachtinymushroom01.nif; a touch breaks it
    # dialogue
    topics = [('ZFW_LB_Arrive', 'Misc', 'Idle', 'IDLE'), ('ZFW_LB_Wounded', 'Misc', 'Idle', 'IDLE'), ('ZFW_LB_Attack', 'Combat', 'Attack', 'ATCK'),
              ('ZFW_LB_PowerAttack', 'Combat', 'PowerAttack', 'POAT'), ('ZFW_LB_Taunt', 'Combat', 'Taunt', 'TAUT'), ('ZFW_LB_Death', 'Combat', 'Death', 'DETH')]
    slot_topic = {'arrive': 0, 'wounded': 1, 'attack_1': 2, 'attack_2': 2, 'power': 3, 'taunt_1': 4, 'taunt_2': 4, 'death': 5}
    for t, (edid, category, subtype, subtype_name) in enumerate(topics):
        tdir = os.path.join(OUT, 'DialogTopics', '%s - %06X_%s' % (edid, ID_TOPIC0 + t, PLUGIN))
        write(os.path.join(tdir, 'RecordData.yaml'), topic(ID_TOPIC0 + t, edid, category, subtype, subtype_name))
        prev = None
        for kind, lb in enumerate(LIGHTBORN):
            for s, slot in enumerate(LINE_SLOTS):
                if slot_topic[slot] != t:
                    continue
                local = ID_INFO0 + INFO_STRIDE * kind + s
                iedid = 'ZFW_LB_%s_%s' % (lb['key'], slot)
                flags = ()
                if slot in ('attack_1', 'taunt_1'):
                    flags = ('Random',)
                elif slot in ('attack_2', 'taunt_2'):
                    flags = ('Random', 'RandomEnd')
                gate = {'arrive': 1, 'wounded': 2}.get(slot)
                write(os.path.join(tdir, 'Responses', '%s - %06X_%s.yaml' % (iedid, local, PLUGIN)),
                      info(local, iedid, lb['lines'][s], fk(ID_NPC0 + kind), flags=flags, previous=prev, gate=gate))
                prev = local
    patch_quest(dark)
    patch_script(gear_block())
    print('Lightborn records written: %d weathers + manifest, lantern, %d effects, %d blessings, %d NPCs + double, %d weapons, 3 nodes, %d topics / %d lines; emergence beam + 7 lights; spell temper perk + keyword; time bend spell; rush shock; boss keyword + TrueHUD boss ini; quest patched, script gear block regenerated'
          % (DARK_TIERS, len(EFFECT_ORDER) + 2, len(LIGHTBORN), len(LIGHTBORN), len(OWN_WEAPONS), len(topics), len(LIGHTBORN) * len(LINE_SLOTS)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
