Scriptname ZFW_ArenaQuest extends Quest
{Zenderal - Fog Wood: the endless-waves arena (curator's design, 2026-11-05).
 Enter from the Fogbound Stone in Whisperwood (placed by this script, so no Vyn cell is edited). Each wave is a
 horde of ONE kind of creature (a theme: regulars, elites, bosses, a shown name, a pack-size scale), drawn from
 the tier for the wave number; the next wave starts once the last is dead. Fixed ladder: tiers by wave number,
 more elites as the waves go, a boss every BOSS_EVERY waves.
 No rewards: the player leaves EPFaction for the run (Enderal's _00E_EPOnDeath pays kill EP only to a killer
 in it) and every corpse is stripped - then DROPS ON THE GROUND, beside it, ammo of the kind the player uses
 (equipped ammo through Papyrus Extender; the Flintlock Overhaul's bullets when a pistol is carried), elites
 and bosses health potions, Ambrosia and mana potions of the wave's tier. Practice death: the player is
 essential for the run; bleedout ends it and sends them back to the stone (ZFW_PlayerAlias, and the 1 s loop
 as the fallback). Timing uses real seconds, so the timescale does not matter.
 Every spawn is in one faction (Ally to itself), ignores friendly hits, fills one of 40 spawn aliases
 (ZFW_SpawnAlias reports hits from other spawns for the Papyrus log) and is pulled back onto the player every
 second: never idle, never searching, never fighting anything else.}

Actor Property PlayerRef Auto
Faction Property EPFaction Auto
{Enderal's EPFaction 039DCE: a killer outside it earns no EP from _00E_EPOnDeath.}
Faction Property ArenaFaction Auto
Activator Property FogStone Auto
ObjectReference Property StoneAnchor Auto
{Fallback anchor only (the first build's Grimlight Gallery marker, whatever a save holds). The spot itself is the
 STONE_* constants below: quest script PROPERTY values live in the save, so a rebuilt plugin cannot move the stone
 through them (2026-11-06: the move ran and put the stone back on the saved Whisperwood coordinates).}
ObjectReference Property WoodStone Auto
{The exit stone inside the wood (tools/01's placed ref 0x961 of ZFW_FogStone, at 0, 320, 48): the beacon stands on it
 (PlaceStoneBeacon; curator, 2026-11-29: "a beacon of Light coming from it so its easy to find within the darkness and fog").}
ObjectReference Property EntryMarker Auto
ObjectReference[] Property SpawnMarkers Auto
WorldSpace Property FogWoodWorld Auto
FormList Property Tier1 Auto
{Each tier is a FormList of THEMES; a theme is a FormList: [0] regulars, [1] elites, [2] bosses, [3] a Message
 whose name is shown, [4] a GlobalVariable scaling the pack size, [5] (optional) a GlobalVariable capping the elites.}
FormList Property Tier2 Auto
FormList Property Tier3 Auto
FormList Property Tier4 Auto
FormList Property Tier5 Auto
FormList Property HealthPotions Auto
{Enderal's Health Potions Cheap / Standard / Quality / Exclusive: index = PotionTier().}
FormList Property ManaPotions Auto
Potion Property Ambrosia Auto
GlobalVariable Property BestWave Auto
GlobalVariable Property CurrentWave Auto
GlobalVariable Property WaveSize Auto
{The current wave's pack size, for the objective text (<Global=ZFW_WaveSize>).}
FormList Property Themes Auto
ObjectReference[] Property CacheMarkers Auto
{40 XMarkers tools/01 put on clear lattice vertices (no tree within a vertex): the chests stand on these. The
 first build snapped random spots to the nearest navmesh vertex, and the lattice keeps the trunk vertices, so a
 chest stood inside a tree.}
Container Property ChestBase Auto
{ZFW_Chest, the Fogbound Cache: an empty small chest the script places and stocks (curator, 2026-11-06).}
FormList Property CachePotions Auto
{Enderal's Protection from Fire / Frost / Shock / Magic potions, every tier it ships.}
Potion Property StaminaPotion Auto
{Every theme in tools/02 order: a theme's index picks its objective (OBJ_WAVE0 + index, OBJ_BOSS0 + index).}
GlobalVariable Property QuestVersion Auto
{The quest's data version a save was last restarted at. A quest instance captures its text-display globals when
 it STARTS, so a save whose quest started before the banners existed never replaces <Global=...>: the Fogbound
 Stone restarts the quest once when this is below QUEST_VERSION (ZFW_StoneScript, outside the quest).}
FormList Property Persist Auto
{What survives that restart: [0] the placed Fogbound Stone.}
Message Property EnterMsg Auto
Message Property LeaveMsg Auto
Message Property RunMsg Auto
{The stone during a run: call the next wave now, leave, or stay (curator, 2026-11-15: waves that never came
 after the last visible kill). Saves made before it exist get it through the QUEST_VERSION restart.}
Light Property LanternPost Auto
{The second layer (tools/07, 2026-11-20): LIGH ZFW_LanternPost, one placed a wave, further out into the wood each time
 (PlaceLanterns).}
FormList Property Darkness Auto
{ZFW_LB_Darkness: the wood's own weather, then ZFW_Dark01-10, one tier a wave (ApplyDarkness); a Lightborn wave runs in
 the wood's own light (LightbornWave; curator 2026-11-29: "keep the woods lit up when fighting Lightborn").}
FormList Property Lightborn Auto
{ZFW_LB_Lightborn: the seven bases in wave order (Tyr, Esara, Morala, Irlanda, Saldrin, Erodan, Malphas).}
FormList Property Blessings Auto
{ZFW_LB_Blessings, same order as the kinds. Granted on a god's death until 2026-12-08 night (curator: "remove the buffs the
 lightborn give you after killing them"); kept only so RemoveBlessings can take an older save's off the player.}
MusicType Property LightbornMusic Auto
{ZFW_LB_Music (tools/07, 2026-11-21): the Lightborn waves' music, on the music stack from the first sign of the god to
 its death or the run's end (BossMusic) - the way SureAI's MQ08 / MQ11a / MQ13c / MQ16 fights Add() _00E_Music_Combat_Epic.
 Was Enderal's "Prophet"; since 2026-12-07 the curator's "Tension Bow", Tyr's theme, and the fallback: each god's own
 theme type comes from FLST ZFW_LB_MusicTypes by FormID (LightbornTheme).}
MusicType Property WaveMusic Auto
{ZFW_LB_MusicWave (tools/07, 2026-11-21): the run's music, on the stack from the arrival in the wood to the run's end
 (RunMusic); the boss type outranks it under a Lightborn. Was FS's "Bloodthirst" (in combat only); since 2026-12-07 the
 curator's "Hidden Place" and "Bones", cycled, through the gaps between waves too ("Keep it playing").}
GlobalVariable Property SayGate Auto
{ZFW_LB_SayGate: 1 while a Lightborn says its arrival line, 2 its wounded line (the INFOs condition on it).}
Topic Property TopicArrive Auto
Topic Property TopicWounded Auto
EffectShader Property ManifestShader Auto
Sound Property ManifestSound Auto
Explosion Property ManifestBurst Auto
Spell Property ChronalDrag Auto
Spell Property BindingChains Auto
Spell Property PillarWard Auto
Spell Property JudgementWard Auto
{ZFW_LB_AbJudgementWard: the ward look on Irlanda while her reflect is up (2026-12-08 evening).}
Perk Property ReflectPerk Auto
{ZFW_LB_ReflectAll: the Rage DLL deals every weapon hit and hostile magic Health loss on its holder to the attacker instead.}
Spell Property GhostAbility Auto
Spell Property StaggerSpell Auto
Activator Property PillarBase Auto
Activator Property StandardBase Auto
Form Property StandardCloth Auto
{_00E_BannerNehrimesian 0EAC23, a MoveableStatic (Papyrus has no type for it): the wind-blown cloth Raise hangs on Tyr's
 standard's crossbar (2026-12-08, curator: the standards were bare posts; CivilWarBanner02 is a frame alone, as Prophecy's War
 Banner found).}
Activator Property GrowthBase Auto
Light Property MarkLight Auto
Light Property GrowthLight Auto
{Morala's Spore Growth glow (2026-11-29): LIGH ZFW_LB_GrowthLight (tools/07), her manifest green, placed 40 above each
 growth by ZFW_LightbornScript.Raise and taken away with it (ZFW_LB_NodeScript.Remove).}
ActorBase Property SaldrinDouble Auto
ActorBase Property SpectralWarrior Auto
ActorBase Property SpectralArcher Auto
ActorBase Property SpectralChampion Auto
ActorBase Property WoodElemental Auto
{Morala's grove (2026-11-29 evening, curator: "summon spriggans periodically" - "wood elementals"): Enderal's _26E_ForestElemental
 11AAC6 ("Wood Elemental", level 26; EGO's record wins), ZFW_LightbornScript.MoralaTick summons GROVE_COUNT every GROVE_EVERY s
 while fewer than GROVE_MAX of her minions live.}
Explosion Property FutureStrike Auto
Explosion Property UnstableBlast Auto
MagicEffect Property RemembranceEffect Auto
{Esara's blessing's marker: while the player had it, every kill restored LB_HEALTH_ON_KILL of their Health (ProcessDeaths). No
 blessing is granted since 2026-12-08 night; the check stays, harmless.}

Int Property BOSS_EVERY = 5 AutoReadOnly
Int Property MAX_SPAWNS = 30 AutoReadOnly
{Hordes (curator, 2026-11-05: "20+"): wave 1 fields FIRST_WAVE, each wave WAVE_STEP more, capped here (the
 arrays and the spawn aliases hold SLOTS). This many live actors with the list's physics, dismemberment and
 equipment-display plugins is untested; the Whisperwood hordes of 8-14 crashed twice on Mihail skeletons.}
Int Property SLOTS = 40 AutoReadOnly
Int Property FIRST_WAVE = 20 AutoReadOnly
Int Property WAVE_STEP = 2 AutoReadOnly
Int Property MIN_PACK = 6 AutoReadOnly
Int Property MAX_ELITES = 5 AutoReadOnly
{Elites per wave: 1 on wave 1, one more every ELITE_EVERY waves, up to MAX_ELITES. They count toward the cap.}
Int Property ELITE_EVERY = 3 AutoReadOnly
Int Property POTION_TIER_WAVES = 4 AutoReadOnly
{Potion quality climbs one tier every this many waves: Cheap 1-4, Standard 5-8, Quality 9-12, Exclusive 13+.}
Float Property SPREAD = 120.0 AutoReadOnly
Float Property FIRST_WAVE_DELAY = 10.0 AutoReadOnly
Float Property NEXT_WAVE_DELAY = 8.0 AutoReadOnly
Float Property AMMO_CHANCE = 0.7 AutoReadOnly
Float Property REGULAR_POTION_CHANCE = 0.1 AutoReadOnly
Float Property ELITE_HEALTH = 1.6 AutoReadOnly
Float Property BOSS_HEALTH = 2.5 AutoReadOnly
Float Property STONE_X = -72640.0 AutoReadOnly
{The Fogbound Stone's spot: cell (-18, 8) of the north-Heartland pine forest, between the Tower Encampment and
 Castle Bleakstar (tools/02 documents the choice). AutoReadOnly = baked into the .pex, so a recompile moves it.}
Float Property STONE_Y = 33856.0 AutoReadOnly
Float Property STONE_Z = 642.0 AutoReadOnly
Float Property STONE_ANGLE = 0.0 AutoReadOnly
Int Property STONE_ANCHOR_ID = 0x132F43 AutoReadOnly
{Tower Encampment map marker in Skyrim.esm (Enderal's), a persistent Vyn ref 5,143 units from the spot.}
Int Property QUEST_VERSION = 3 AutoReadOnly
{Bump to force one restart of the quest on existing saves (new objectives, text-display globals, properties).}
Int Property FRIEND_HITS = 100000 AutoReadOnly
{iFriendHitCombatAllowed / iFriendHitNonCombatAllowed for the run: the hits an ally may land before the victim turns
 on it (4 / 2). The hit log of 2026-11-06 showed bandits turning on bandits over their own spell projectiles.}
Int Property STUCK_SECONDS = 8 AutoReadOnly
{A live spawn that moves less than STUCK_MOVE units in this many seconds while the player is farther than
 STUCK_RANGE is logged (base, weapon, combat state, target) and teleported onto a spawn marker: a Vagrant stood
 still through a wave (curator, 2026-11-06), cause unknown until the log says.}
Float Property STUCK_MOVE = 48.0 AutoReadOnly
Float Property STUCK_RANGE = 400.0 AutoReadOnly
Float Property FAR_RANGE = 1800.0 AutoReadOnly
{Converge (curator, 2026-11-06: enemies got lost in the wood, stood in the distance doing nothing, the last one
 could not be found): a live spawn farther than this from the player for FAR_SECONDS is moved to the clear
 marker nearest the player, at least NEAR_MIN away, and restarted on them. The fog shows 2,500 units.}
Int Property FAR_SECONDS = 5 AutoReadOnly
Float Property NEAR_MIN = 500.0 AutoReadOnly
Float Property CORPSE_WIPE_DELAY = 2.0 AutoReadOnly
{Curator, 2026-11-09: the ground is cleaned each wave. Corpses go this long after the wave clears (a fresh corpse
 may still have IED's weapon job queued, see Doom); loot and every loose piece of gear go when the next wave comes.}
Float Property SWEEP_RADIUS = 24000.0 AutoReadOnly
{SweepGround's reach from the player: the whole 6x6-cell wood from anywhere in it (loaded refs only).}
Float Property FORCED_WAVE_DELAY = 3.0 AutoReadOnly
{Seconds from the stone's call BETWEEN waves to the next spawn (during a wave the call gathers instead, see GATHER_RING).}
Float Property GATHER_RING = 320.0 AutoReadOnly
Float Property GATHER_RING_OUTER = 440.0 AutoReadOnly
Int Property GATHER_INNER = 12 AutoReadOnly
Float Property GATHER_DROP = 64.0 AutoReadOnly
{The stone's gather (curator, 2026-11-20: the stone must never clear a wave, only bring what is left to it so the
 wave ends by the player's hand; until then it wiped the wave and spawned the next): every living spawn and every
 living Lightborn minion is set on a ring round the stone, GATHER_INNER of them at GATHER_RING, the rest at
 GATHER_RING_OUTER, GATHER_DROP above the stone's height so the rolling ground is landed on, never entered.
 tools/01 keeps the ENTRY_CLEAR square (768 units round the entry) free of trunks and the stone stands 320 north
 of the entry, so the outer ring stays inside it. Nodes (standards, growths, pillars) stay where they are.}
Float Property GATHER_SETTLE = 1.5 AutoReadOnly
{Seconds the stone's call waits after moving the spawns before it audits them (AuditSpawns, 2026-12-07): a moved actor's
 3D takes a moment to load beside the player.}
Float Property MANIFEST_MIN = 350.0 AutoReadOnly
Float Property MANIFEST_MAX = 900.0 AutoReadOnly
Float Property MANIFEST_ENTER_CLIP = 5.0 AutoReadOnly
{NocturnalRisingPool_Enter.hkx runs 5 s: the body rises out of Nocturnal's pool (below the actor's origin) into its hover
 (above it). With the origin on the ground that pool is the earth itself, so the god rises out of the ground (curator,
 2026-11-28: "Tyr does not rise from the ground like Nocturnal"; until then the origin was lifted 160 up and the shape
 drifted down, a descent from the sky with the rise lost in mid-air). The rise through the ground is the clip's FIRST
 second (the lowest foot read -152 at 0.5 s and the body stood at ground height by 1 s, recording 2026-11-28 16:37),
 so the actor must be seen from the clip's first frame: hidden (alpha 0, Enable without fade) until the events are sent,
 MANIFEST_ALPHA at once after them. The feet are measured only once the clip has finished, in the hover loop.}
Float Property MANIFEST_ALPHA = 0.65 AutoReadOnly
{The shape's alpha through the emergence (half-seen by design; 0.5 was too faint for the rise in the fog).}
Float Property MANIFEST_SETTLE = 1.5 AutoReadOnly
{Seconds for the last leg, the hovering feet down onto the ground.}
Float Property MANIFEST_FOOT_HEIGHT = 7.5 AutoReadOnly
{A standing foot node's height above the actor's origin, when the player's cannot be read.}
Float Property MANIFEST_BEAM_LENGTH = 1024.0 AutoReadOnly
Float Property MANIFEST_MIST_RING = 170.0 AutoReadOnly
Int Property ID_MANIFEST_WEATHER = 0x42D8 AutoReadOnly
Int Property ID_MANIFEST_BEAM = 0x42D9 AutoReadOnly
Int Property ID_MANIFEST_LIGHTS = 0x42E1 AutoReadOnly
Int Property ID_MANIFEST_MIST = 0x0B9456 AutoReadOnly
Int Property ID_MANIFEST_PUFF = 0x0EBB73 AutoReadOnly
Int Property ID_MANIFEST_RUMBLE = 0x1080C9 AutoReadOnly
Int Property ID_LB_RACES = 0x42FD AutoReadOnly
Int Property ID_STONE_BEACON_LIGHT = 0x4301 AutoReadOnly
{The stone's beacon (2026-11-29 evening): the manifest beam (ID_MANIFEST_BEAM, Argent Verdict's sky beam) stood on the exit
 stone at BEACON_SCALE for the whole run, its strips reaching the ground, and LIGH ZFW_StoneBeaconLight (warm white, radius
 2000) over it; placed at the run's start, re-placed by the tick if a save or a cell purge lost it, doomed at the run's end.}
Float Property BEACON_SCALE = 1.6 AutoReadOnly
{A Lightborn's emergence (curator, 2026-11-20). The spot: a cache or spawn marker (a clear lattice vertex at ground
 height) between MANIFEST_MIN and MANIFEST_MAX from the player, the one most in front of them (ManifestSpot); the beam
 stands MANIFEST_BEAM_LENGTH above it (Argent Verdict's Smite: its strips run down onto the ground) and four mist
 swirls ring it at MANIFEST_MIST_RING. The shape's origin is set on the vertex itself and the Enter clip lifts the
 body up out of the ground (2026-11-28, curator: like Nocturnal; the first build lifted the origin 160 up and drifted
 it down, so the rise happened in mid-air and read as a descent). The landing (2026-11-28, earlier the same day): the
 Nocturnal clips offset the body from the actor, Enter rising it out of the pool into a hover above the origin, Exit
 sinking it back below; the exit on the ground put the body under the terrain and combat popped it out. So no exit:
 once Enter has run (MANIFEST_ENTER_CLIP) the lowest foot's height over the origin is read (LowestFootZ, SKSE
 NetImmerse), the actor is translated down by that less a standing foot (MANIFEST_SETTLE s) so the feet touch the
 ground, then the origin is put back on the spot as the pose snaps to standing (IdleForceDefaultState) inside the
 burst: the feet stay where they are. Forms by FormID, no quest
 property: ours in PLUGIN_FILE (tools/07: WTHR ZFW_LB_Manifest, ACTI ZFW_LB_Beam, FLST ZFW_LB_ManifestLights, FLST
 ZFW_LB_Races: the knockdown-immune race copies, LightbornRace), Skyrim.esm's FXMistLowSwirls01Long, FXDragonPriestSmallExplosion (the Father fight's puff), QSTTG09NocturnalFloorRumbleSD.}
Float Property STALL_SECONDS = 60.0 AutoReadOnly
{No kill for this long with LAST_FEW or fewer alive: every remaining spawn that cannot see the player is brought
 to them, wherever it stands (NO_KILL_SECONDS only fetches the far ones), and a spawn bleeding out at 0 Health is
 killed outright (an essential base never dies on its own). Each is logged.}
Float Property PLACE_TIMEOUT = 120.0 AutoReadOnly
{SpawnWave holds the wave logic (Placing) while it places a wave: a tick that takes over after TICK_TIMEOUT must not start
 a second wave on top of a slow one (2026-12-07: 20-30 placements of ~12 latent calls each outlast TICK_TIMEOUT on a slow
 machine, and the second SpawnWave overwrote the first's slots - its actors stayed alive and off the books). Past this
 long the placing thread is taken for dead and the loop goes on.}
String Property BUILD = "2026-12-07g" AutoReadOnly
{The script build, in the run's first log line and the stone's status line: a player's log says which build they ran.}
Float Property WIPE_TIMEOUT = 30.0 AutoReadOnly
{The wipe worker (OnWipe: corpse Disable/Delete, the doomed queue, drops, ground) has this long; past it the tick abandons
 it, logs the step and ref it was on, and never touches that ref again (RememberHung). 2026-12-07: two players' waves
 cleared and no next wave came - a latent call in the wipe that never returned had hung the tick, and every TICK_TIMEOUT
 takeover re-entered it. The tick no longer waits on any Disable or Delete.}
Float Property TICK_TIMEOUT = 30.0 AutoReadOnly
{A tick that has not finished in this long died of an error (its InTick flag never cleared): the next one runs.}
Float Property MANIFEST_TIMEOUT = 120.0 AutoReadOnly
{Manifesting holds the wave logic at most this long (a manifestation is ~9 s; wave 10's took 53 s of Papyrus lag).}
Int Property LAST_FEW = 3 AutoReadOnly
{Gather (tester report, 2026-11-07: a wave's last enemies could not be found, so the next wave never came): with
 this many or fewer alive and no kill for NO_KILL_SECONDS, every live spawn farther than NO_KILL_RANGE from the
 player is brought to the clear marker nearest the player. Nearer ones are left alone: a long boss fight is not a
 lost enemy.}
Float Property NO_KILL_SECONDS = 20.0 AutoReadOnly
Float Property NO_KILL_RANGE = 600.0 AutoReadOnly
Float Property BOUND = 11500.0 AutoReadOnly
{The wood is 6x6 cells round the origin with walls 512 inside the edge; a player past this on either axis is put
 back at the entry (the curator ran off the edge of the map: the invisible walls did not hold).}
String Property PLUGIN_FILE = "Zenderal - Fog Wood.esp" AutoReadOnly
String Property DEV_PLUGIN_FILE = "Zenderal - Fog Wood Dev.esp" AutoReadOnly
{The curator's personal plugin (src/FogWoodDev; never shipped: Wabbajack Ignore). While it is loaded with its GLOB
 ZFW_DevMode (0x800) at 1, DevMode() is true: the console does not end a run and god mode is not refused anywhere.}
String Property UNSENT_FILE = "Zenderal - Necromancers.esp" AutoReadOnly
{The Unsent (src/Necromancers) join the undead waves without a master (2026-12-08, curator: "Undead can be a mix of
 skeletons, lost ones and Unsent (at higher waves)"): FillUnsent, at run start, reverts the three UNSENT_* FormLists (empty
 in our plugin) and adds their NPC records by FormID from this file when it is loaded. A theme pool holds such a list as
 ONE entry (PickBase picks inside it, an empty list is re-rolled), so the table's ratio holds and a missing plugin leaves
 Enderal's dead.}
Int Property ID_UNSENT_REGULARS = 0x83E AutoReadOnly
Int Property ID_UNSENT_ELITES = 0x83F AutoReadOnly
Int Property ID_UNSENT_LORDS = 0x840 AutoReadOnly
Int Property ID_HORDE_PERK = 0x841 AutoReadOnly
{ZFW_HordePerk (tools/02; 2026-12-08, curator: mixed waves must "not damage each other, only the player and player
 summons / companions"): every spawn's weapon and spell damage x0 against a target in the arena faction. The faction
 (Ally to itself) and IgnoreFriendlyHits already keep a stray hit from starting a fight; this makes the hit do nothing.}
Int Property ROGUE_ID = 0x81F AutoReadOnly
{The Rogue (curator, 2026-11-15): a man in the Set of the Tracker sitting on the fence base by the Castle Bleakstar
 road sign in Dark Valley takes the player in; the Vyn stone is retired. His forms are read from our own plugin by
 FormID (not properties): a quest's properties are captured at its start, and the stone that used to trigger the
 restart is gone, so an existing save gets him on its next load.}
Int Property ROGUE_SEAT_ID = 0x06411B AutoReadOnly
{InvisibleChairMarker (Skyrim.esm): the furniture his _DefaultSitLinkedRef package sits him in, placed on the wall.}
Int Property ROGUE_ANCHOR_ID = 0x053B65 AutoReadOnly
{Alchemist's Abandoned Camp map marker: a persistent Vyn ref 5,400 units from the seat, as the stone used one.}
Float Property ROGUE_X = -80200.8 AutoReadOnly
{The seat (curator, 2026-11-19: "make him sit on this rock", then a drawing: the front-left of the rock seen from
 the south, legs over the edge): on top of the boulder RockL05 0548FA (origin -80154.4, 42882.8, 1152.1, yaw 314.2
 deg; crown at 1338, 300 across) beside the hay cart 12DABB on the road 540 units south-west of the Castle
 Bleakstar sign, cell WaldTuerme 001D6C. Hips at the crown's south-west edge (102 units out from the crown centre
 at heading 210: the winning mesh's surface there is 1310 and ends within 20 units ahead - a drop, so the lower
 legs hang over it), facing 195.0, where the road and the curator's camera were; the chair marker's root is the
 sitter's feet, 32 below the surface (scratchpad rock_seat.py, from the mesh).}
Float Property ROGUE_Y = 42783.0 AutoReadOnly
Float Property ROGUE_Z = 1277.6 AutoReadOnly
Float Property ROGUE_ANGLE = 195.0 AutoReadOnly
Int Property ROGUE_VERSION = 4 AutoReadOnly
{Bump when ROGUE_X/Y/Z/ANGLE move: a save's Rogue and seat are moved to the new spot on the next load.
 1 = the fence base's top centre (-79196.0, 43197.1), placed disabled and never seen; 2 = its front edge, 50 along
 the wall (-79195.6, 43215.1, 1144.6, -47.4; log-verified sitting); 3 = the boulder's east edge facing the cart
 (-80026.4, 42826.2, 1271.0, 105; seen sitting, "the wrong side"); 4 = its south-west edge facing the road.}
String Property DAKEYRAS_PRESET = "ZFW_Dakeyras" AutoReadOnly
{The curator's RaceMenu preset "Zen's Joseph Goatee" as tools/06 rewrites it (its Beards of Power goatee named by
 local id, the plugin in modNames; the first load left him beardless), SKSE/Plugins/CharGen/Presets/<name>.jslot in
 Patch Collection: RaceMenu
 loads it onto him at runtime (CharGen.LoadCharacterPresetEx: head parts, every slider including RaceMenu-only
 ones, tints), since no Creation Kit here can bake facegen and the record alone draws a dark face (2026-11-19).}
Int Property DAKEYRAS_HAIR_ID = 0x839 AutoReadOnly
{CLFM ZFW_DakeyrasHair: RaceMenu writes the preset's hair colour into the colour form it is given.}
Int Property DAKEYRAS_FACE_VERSION = 2 AutoReadOnly
{Bump to re-apply the preset to a save that already had it. 1 = the curator's file as is (no goatee); 2 = ZFW_Dakeyras.}
Int Property GOATEE_ID = 0x974 AutoReadOnly
{BoP_new_mustache_01b of Beards of Power.esp (ESL-flagged): the preset's goatee, which RaceMenu's preset load left off
 him twice (2026-11-19/20); set with the engine's own Actor.ChangeHeadPart after the preset. Facial hair = type 4.}
Int Property GEAR_VERSION = 6 AutoReadOnly
{1 = a Flintlock Pistol (AdventurerFlintlockPack 0x838) with 30 Flintlock Bullets (Flintlock Overhaul 0x800) and a
 Steel Dagger (019E7F), given once and worn (curator, 2026-11-20: "a real pistol and dagger"); 2 = the dagger in the
 right hand and the pistol in the left by slot (the pistol hung on his back: whichever hand it took, the holster
 rule did not move it), both hands logged (the log: dagger right, pistol left, still on his back; IsEquipped reports False for a left-hand
 weapon while GetEquippedWeapon(True) names it); 3 = pistol right, dagger left: the right-hand rule is the one the
 enemies' pistols holster by (still on the back: see EnsureGear); 4 = no pistol worn, an IED custom display of it
 on the holster node, the dagger right.}
Int Property PERKS_VERSION = 1 AutoReadOnly
{1 = the Trickster tree's bow perks and the whole Blade Dancer tree, 26 records (EGO's versions win), with level 90
 in the record (curator, 2026-11-20: "level 90 with marksman and one handed perks").}
Int Property ROGUE_OUTFIT_ID = 0x820 AutoReadOnly
{OTFT ZFW_RogueOutfit; SetOutfit once per OUTFIT_VERSION, because an existing actor keeps the items his old outfit gave
 him (the hood, the cuirass with the mouth wrap) until the outfit is set again.}
Int Property OUTFIT_VERSION = 2 AutoReadOnly
{1 = Tracker set without the hood, the cuirass on the mask-hidden mesh copies (2026-11-19); 2 = the same, forced: the
 old cuirass and hood taken off him and the new cuirass equipped (SetOutfit alone left the wrap on).}
Int Property DAKEYRAS_CUIRASS_ID = 0x83B AutoReadOnly
{ARMO ZFW_DakeyrasCuirass (tools/02): the Tracker cuirass on tools/05's mesh copies with the mouth wrap gone.}
Int Property TRACKER_CUIRASS_ID = 0x0508C6 AutoReadOnly
{_25E_LSet_PathfindersCuirass, with the wrap.}
Int Property TRACKER_HOOD_ID = 0x0508CB AutoReadOnly
{_25E_LSet_PathfinderHood.}
Int Property GODMODE_GLOBAL_ID = 0x827 AutoReadOnly
{GLOB ZFW_GodMode: 1 while god mode is on. No condition function reads god mode, so UpdateGodMode sets it when the
 dialogue menu opens (and each idle tick), and the Rogue's "Take me" topic answers with a refusal while it is 1
 (ZFW_RogueTakeRefuseInfo; the normal answer and its fragment need 0). Read by FormID like the other Rogue forms.
 Stays 0 in dev mode (DevMode: the curator's Zenderal - Fog Wood Dev.esp).}
Int Property STONE_VERSION = 3 AutoReadOnly
{Bump when STONE_X/Y/Z move: a save's already placed stone is moved to the new spot on the next load.
 1 = Whisperwood (-83776, 16832, 4452); 2 = pine forest through saved properties (never moved); 3 = constants.}
Float Property IDLE_TICK = 10.0 AutoReadOnly
{Seconds between the idle ticks (no run on) that keep the Rogue seated and trace him once per load.}
Int Property TRACE_BUDGET = 120 AutoReadOnly
{Papyrus-log lines a run may write about spawns hitting or targeting each other.}
String Property FLINTLOCK = "Zenderal - Flintlock Overhaul.esp" AutoReadOnly
Int Property OBJ_CLEARED = 1 AutoReadOnly
{Quest objectives are the wave banner (curator: large, centred, like the quest prompts). Text replacement
 fills <Global=ZFW_CurrentWave>, <Global=ZFW_WaveSize> and, on boss waves, <Alias=ZFW_Spawn01> (the boss).}
Int Property OBJ_START = 2 AutoReadOnly
Int Property OBJ_WAVE0 = 10 AutoReadOnly
Int Property OBJ_BOSS0 = 50 AutoReadOnly
Int Property OBJ_CACHES = 3 AutoReadOnly
Int Property CHESTS_AT_START = 6 AutoReadOnly
{Fogbound Caches: this many at the start of a run, CHESTS_PER_BOSS more after every boss wave, up to the array.
 Each sits on the navmesh within CHEST_SPREAD of a random spawn marker or the entry.}
Int Property CHESTS_PER_BOSS = 3 AutoReadOnly
Int Property LIGHTBORN_EVERY = 5 AutoReadOnly
{Every this many waves, up to the seventh, the wave is one Lightborn instead of a horde (waves 5-35).}
Float Property LANTERN_FIRST = 450.0 AutoReadOnly
{Lantern posts (curator, 2026-11-28: one a wave, spanning further out into the wood, never next to each other): wave
 w's post stands LANTERN_FIRST + LANTERN_STEP * w from the entry, LANTERN_MAX at most, on a golden-angle spiral
 (w * 137.5 degrees), at least LANTERN_APART from every standing post; the posts stay lit until the run ends.}
Float Property LANTERN_STEP = 160.0 AutoReadOnly
Float Property LANTERN_MAX = 2400.0 AutoReadOnly
Float Property LANTERN_APART = 450.0 AutoReadOnly
Float Property LB_WEAPON_SPEED = 1.4 AutoReadOnly
{Every Lightborn's WeaponSpeedMult / LeftWeaponSpeedMult (curator, 2026-11-28: 'hyper aggressive when using melee,
 attacking constantly and fast'; the styles' offensive weights carry the rest). An NPC's reads 0 and counts as 1, so
 it is set, never modded.}
Int Property OBJ_LB0 = 90 AutoReadOnly
{Objective OBJ_LB0 + kind: "the fog takes the shape of <name>".}
Int Property OBJ_ABILITY0 = 100 AutoReadOnly
{Objective OBJ_ABILITY0 + n: a Lightborn ability's banner (tools/07 ABILITY_BANNERS; the generated AbilityBanner(key)
 shows it through ShowAbility). Curator, 2026-11-29: "when a Spore spawns have the large text appear to notify the player,
 like the wave text, do the same for other Lightborn abilities".}
Float Property LB_HEALTH_ON_KILL = 0.15 AutoReadOnly
Float Property ERODAN_SPEED_MULT = 2.0 AutoReadOnly
{Erodan's WeaponSpeedMult is LB_WEAPON_SPEED x this (2026-12-08 night, curator: "give Erodan 100% more attack speed"; "I just
 watched a user spam light attacks with 1h sword to beat him"): 2.8, set in SpawnLightborn with the rest. Saldrin's doubles
 keep LB_WEAPON_SPEED.}
Float Property LB_DAMAGE_MULT = 0.77 AutoReadOnly
{AttackDamageMult on every Lightborn: 1.0 / 1.3 since 2026-11-28, when the seven became ActorTypeBoss (curator: 'tag the
 Lightborn as Bosses') and Enemy Threat's ZET_BossPerk began multiplying what they deal by 1.3 (tools/07 BOSS_DEALT;
 the spell temper divides the same way), so a power attack still lands as the curator approved it below.
 1.6 until 2026-11-20: EGO's Adept already makes the player take 1.6x, and with
 skill 100 (+50%) and the power attack's x2 Erodan's 70-damage greatsword reached 576 before armor; the curator capped
 the melee. The weapons' own damage (tools/07 OWN_WEAPONS, 28-34) now carries the fight: a power attack is at most
 about 200 before armor at Adept, a light hit about 120.}
Float Property SIN_COOLDOWN = 8.0 AutoReadOnly
{Irlanda answers each kind of sin (healing, sorcery, dodging) at most once per this many seconds.}
Float Property CHAINS_COOLDOWN = 20.0 AutoReadOnly
{The dodging sin's own cooldown (2026-12-08; was SIN_COOLDOWN's 8 s): Binding Chains (-90% SpeedMult, 2 s since the same day, was 3)
 at most once per this many seconds - the curator asked for the Lightborn to slow the player less often.}

ObjectReference StoneRef                        ; the retired Vyn stone of saves from before the Rogue (RetireStone)
ObjectReference RogueRef
ObjectReference SeatRef
Int RoguePlaced = 0
Bool RogueTraced = False                        ; one "ZFW: the Rogue at" line per load, once his 3D is in
Int FaceApplied = 0                             ; DAKEYRAS_FACE_VERSION once RaceMenu has put the preset on him
Int OutfitApplied = 0                           ; OUTFIT_VERSION once SetOutfit has run on him
Int GearApplied = 0                             ; GEAR_VERSION once he has the pistol and dagger
Int PerksApplied = 0                            ; PERKS_VERSION once he has the perks
Int StonePlaced = 0
Bool Property Running = False Auto Hidden
Bool WaveActive = False
Int Wave = 0
Float NextWaveAt = 0.0
Float LastKillAt = 0.0
Float LastGatherAt = 0.0
Float CorpseWipeAt = 0.0
Bool InTick = False
Bool Manifesting = False                        ; a Lightborn is emerging (SpawnLightborn): no wave logic until it lands
Float ManifestStarted = 0.0                     ; (2026-11-20: wave 10's emergence outlasted TICK_TIMEOUT under Papyrus lag,
                                                ; the loop "took over", saw no active wave and spawned wave 11 on top of Esara)
Bool BossMusicOn = False                        ; a Lightborn theme is on the music stack (BossMusic)
MusicType BossTheme = None                      ; the theme BossMusic put on (per god since 2026-12-07); taken off by the same hand
Bool RunMusicOn = False                         ; WaveMusic is on the music stack (RunMusic)
Bool GatherAsked = False                        ; the stone asked for a gather; the loop acts on it (GatherToStone)
ObjectReference GatherStone = None              ; the stone the player activated for it
ObjectReference[] ManifestFX                    ; the mist swirls round a Lightborn's emergence; they stay with the fight (LightbornCleanup)
ObjectReference ManifestBeamRef = None          ; the emergence's beam and light, gone when the shape lands (ManifestEnd)
ObjectReference ManifestLightRef = None
ObjectReference StoneBeaconRef = None            ; the exit stone's beacon beam and light (PlaceStoneBeacon)
ObjectReference StoneBeaconLightRef = None
Int StallTraces = 0                             ; per wave: how many times the remaining spawns were logged
Float TickStarted = 0.0
Bool Placing = False                            ; SpawnWave is placing a wave (PLACE_TIMEOUT)
Float PlacingStarted = 0.0
Int LoadedCount = 0                             ; living spawns with 3D, counted by ProcessDeaths each tick
Bool Wiping = False                             ; the wipe worker (OnWipe) is running (WIPE_TIMEOUT)
Float WipeStarted = 0.0
String WipeStep = ""                            ; what the worker is doing, for the timeout's trace
ObjectReference WipeRef = None                  ; the ref the worker is acting on
Bool DropsAsked = False                         ; the next wipe also rotates the drops (a new wave)
Bool GroundAsked = False                        ; ... and sweeps the ground
Actor[] ToWipe                                  ; corpses handed to the worker by ClearCorpses (the tick never Disables)
Int ToWipeCount = 0
String TickStep = ""                            ; what the tick is doing, for the takeover's trace
ObjectReference TickRef = None                  ; the ref the tick is acting on
ObjectReference[] HungRefs                      ; refs whose latent call hung a tick or the wipe: never touched again this run
String[] HungSteps                              ; the step each hung at (a ref-less step is skipped for the run)
Int HungCount = 0
Int EPRank = 0
Actor[] Spawned
Bool[] SpawnedElite
Bool[] SpawnedBoss
Actor[] Corpses
Int CorpseCount = 0
Actor[] Doomed                                  ; disabled this tick, deleted on a later one (DeleteDoomed): a player's
Int DoomedCount = 0                             ; crash-2026-11-07-05-00-46.log is SkyrimSE.exe+0FDDB2D (a weapon re-hung on a
ObjectReference[] DoomedRefs                    ; the same for placed FX (manifest beam, light, mist swirls): DoomRef()
Int DoomedRefCount = 0
                                                ; freed 3D root) on an arena skeleton this script had just Disable()d + Delete()d
                                                ; in one frame; see arch-docs/patches/EnemyDensity.md, sixth postmortem
ObjectReference[] Drops
Int DropCount = 0
ObjectReference[] OldDrops
Int OldDropCount = 0
Bool Busy = False
FormList LastTheme
Int TraceBudget = 0
Int ShownObjective = -1
Int ShownAbility = -1
String EndNote = ""
ObjectReference[] Chests
Int ChestCount = 0
Bool[] CacheUsed
Float[] LastX
Float[] LastY
Int[] StillFor
Int[] FarFor
Int SavedFriendHits = -1
Int SavedFriendHitsNC = -1
ObjectReference[] Lanterns                      ; 2026-11-20 to 11-28: the wave's three posts (cleared on old saves by ClearLanterns)
ObjectReference[] LanternParts                  ; their hanging lanterns + candle flames (2 per post), placed at the hook
ObjectReference[] LanternPosts                  ; since 2026-11-28: every post of the run, one a wave (40 slots, the oldest recycled)
ObjectReference[] LanternPartRefs               ; their hanging lanterns + flames, 2 per slot
Int LanternCount = 0
Int[] LanternMarkers                            ; their cache-marker indices (never a cache there, never twice running)
Actor LightbornRef                              ; the Lightborn of the current wave, if any (the first of a pair)
Int LightbornKind = -1
Bool WoundedSaid = False
Actor LightbornRef2                             ; the second god of a pair wave (LightbornPairWave, 2026-12-08 night), else None
Int LightbornKind2 = -1
Bool WoundedSaid2 = False
Int DarkTier = -1                               ; the weather tier in force (-1 = none: Vyn's own)
Float[] SinAt                                   ; Irlanda: when each sin was last answered

Event OnInit()
	Spawned = new Actor[40]
	SpawnedElite = new Bool[40]
	SpawnedBoss = new Bool[40]
	Corpses = new Actor[80]
	Doomed = new Actor[120]
	Drops = new ObjectReference[128]
	OldDrops = new ObjectReference[128]
	Chests = new ObjectReference[32]
	LastX = new Float[40]
	LastY = new Float[40]
	StillFor = new Int[40]
	FarFor = new Int[40]
	ToWipe = new Actor[80]
	RegisterForModEvent("ZFW_Wipe", "OnWipe")
	RegisterForSingleUpdate(3.0)
EndEvent

ObjectReference Function Anchor()
	{The persistent Vyn ref the stone is placed at and moved through, by FormID (a saved property would be stale).}
	ObjectReference anchor = Game.GetFormFromFile(STONE_ANCHOR_ID, "Skyrim.esm") as ObjectReference
	If anchor == None
		anchor = StoneAnchor
	EndIf
	Return anchor
EndFunction

Function EnsureGuide()
	{Every load and every idle tick: the Vyn stone of an older save goes, the Rogue sits by the road sign.}
	RetireStone()
	EnsureRogue()
	RegisterForMenu("Dialogue Menu")        ; idempotent; the god-mode global is set as the menu opens
	UpdateGodMode()
EndFunction

Bool Function DevMode()
	{True while the curator's dev plugin is loaded and its ZFW_DevMode global is 1 ("set ZFW_DevMode to 0" in the console
	 tests the restrictions with the plugin still loaded). IsPluginInstalled first: GetFormFromFile on a plugin that is
	 not loaded logs a Papyrus error.}
	If !Game.IsPluginInstalled(DEV_PLUGIN_FILE)
		Return False
	EndIf
	GlobalVariable g = Game.GetFormFromFile(0x800, DEV_PLUGIN_FILE) as GlobalVariable
	Return g != None && g.GetValue() >= 1.0
EndFunction

Bool Function Immortal()
	{God mode on and no dev mode: the fog refuses the player (the dialogue global, the stone, RogueTake, the tick).}
	Return PO3_SKSEFunctions.GetGodMode() && !DevMode()
EndFunction

Function UpdateGodMode()
	{GLOB ZFW_GodMode = god mode on (and no dev mode), read by the conditions of the Rogue's "Take me" answers.}
	GlobalVariable g = Game.GetFormFromFile(GODMODE_GLOBAL_ID, PLUGIN_FILE) as GlobalVariable
	If g != None
		If Immortal()
			g.SetValue(1.0)
		Else
			g.SetValue(0.0)
		EndIf
	EndIf
EndFunction

Function RetireStone()
	{The entry stone the quest used to place in the pine forest (curator, 2026-11-15: a person takes you in now).}
	If StoneRef != None
		StoneRef.Disable()
		StoneRef.Delete()
		StoneRef = None
		Debug.Trace("ZFW: the Vyn stone is gone; the Rogue takes you now")
	EndIf
EndFunction

Function EnsureRogue()
	{Places the Rogue and his seat once (persistent, so they survive cell resets and saves), puts him back on the wall
	 when something knocked him off it, and moves both when the spot changed (ROGUE_VERSION). The seat is linked to
	 him (Papyrus Extender SetLinkedRef), which is what his sit package (ZFW_DakeyrasSit, target = linked ref) sits
	 him in. THE LINK DOES NOT SURVIVE A SAVE/LOAD (both 2026-11-20 loads: sitting, package 0x83C, linked False), so
	 the first package re-evaluation after a load sent him to his sandbox package and the watchdog's MoveTo had
	 nothing to seat him in ("keeps standing up", curator): every pass re-links first.}
	ActorBase base = Game.GetFormFromFile(ROGUE_ID, PLUGIN_FILE) as ActorBase
	Furniture seat = Game.GetFormFromFile(ROGUE_SEAT_ID, "Skyrim.esm") as Furniture
	ObjectReference anchor = Game.GetFormFromFile(ROGUE_ANCHOR_ID, "Skyrim.esm") as ObjectReference
	If base == None || seat == None || anchor == None
		Return
	EndIf
	If (RogueRef == None || SeatRef == None) && Persist != None
		Int i = 0                               ; back from the quest restart: an actor, the seat, or an old stone
		While i < Persist.GetSize()
			ObjectReference kept = Persist.GetAt(i) as ObjectReference
			If kept != None
				If (kept as Actor) != None
					RogueRef = kept             ; RoguePlaced is 0 after a restart: the move below is idempotent
				ElseIf kept.GetBaseObject() == seat
					SeatRef = kept
				ElseIf StoneRef == None
					StoneRef = kept
				EndIf
			EndIf
			i += 1
		EndWhile
	EndIf
	If SeatRef == None
		SeatRef = anchor.PlaceAtMe(seat, 1, True, True)
		SeatRef.SetPosition(ROGUE_X, ROGUE_Y, ROGUE_Z)
		SeatRef.SetAngle(0.0, 0.0, ROGUE_ANGLE)
	ElseIf RoguePlaced != ROGUE_VERSION
		SeatRef.MoveTo(anchor)                  ; into the new spot's cell first: SetPosition alone stays in the old one
		SeatRef.SetPosition(ROGUE_X, ROGUE_Y, ROGUE_Z)
		SeatRef.SetAngle(0.0, 0.0, ROGUE_ANGLE)
	EndIf
	If SeatRef.IsDisabled()
		SeatRef.Enable()                        ; PlaceAtMe's abInitiallyDisabled: the first build (2026-11-15) enabled neither
	EndIf                                       ; the seat nor him, so he sat in every save invisible until 2026-11-19
	If RogueRef == None
		RogueRef = anchor.PlaceAtMe(base, 1, True, True)
		RogueRef.Enable()
		PO3_SKSEFunctions.SetLinkedRef(RogueRef, SeatRef)
		SeatRogue()
		Debug.Trace("ZFW: the Rogue placed at " + ROGUE_X + ", " + ROGUE_Y + ", " + ROGUE_Z)
	ElseIf RoguePlaced != ROGUE_VERSION || RogueRef.IsDisabled()
		RogueRef.Enable()
		RogueRef.MoveTo(anchor)
		PO3_SKSEFunctions.SetLinkedRef(RogueRef, SeatRef)
		SeatRogue()
		Debug.Trace("ZFW: the Rogue moved to " + ROGUE_X + ", " + ROGUE_Y + ", " + ROGUE_Z + " (version " + ROGUE_VERSION + ")")
	EndIf
	Actor dakeyras = RogueRef as Actor
	If RogueRef.GetLinkedRef() != SeatRef
		PO3_SKSEFunctions.SetLinkedRef(RogueRef, SeatRef)   ; gone after every load: his sit package targets it
		Debug.Trace("ZFW: Dakeyras' seat link was missing: linked again (" + (RogueRef.GetLinkedRef() == SeatRef) + ")")
	EndIf
	dakeyras.SetGhost(True)                     ; no hit lands on him and no combat AI picks him (curator: never aggro'd)
	If OutfitApplied != OUTFIT_VERSION && RogueRef.Is3DLoaded()
		Outfit o = Game.GetFormFromFile(ROGUE_OUTFIT_ID, PLUGIN_FILE) as Outfit
		Armor cuirass = Game.GetFormFromFile(DAKEYRAS_CUIRASS_ID, PLUGIN_FILE) as Armor
		If o != None && cuirass != None
			dakeyras.RemoveItem(Game.GetFormFromFile(TRACKER_CUIRASS_ID, "Skyrim.esm"), 99, True)   ; the cuirass with the wrap
			dakeyras.RemoveItem(Game.GetFormFromFile(TRACKER_HOOD_ID, "Skyrim.esm"), 99, True)      ; the hood
			dakeyras.SetOutfit(o)               ; a no-op when the record already names it (version 1 showed the wrap still on)
			dakeyras.AddItem(cuirass, 1, True)
			dakeyras.EquipItem(cuirass, False, True)
			OutfitApplied = OUTFIT_VERSION
			Debug.Trace("ZFW: Dakeyras' outfit set (version " + OUTFIT_VERSION + "); worn on the body: " + dakeyras.GetWornForm(0x00000004))
		EndIf
	EndIf
	If !Running && RogueRef.Is3DLoaded() && !dakeyras.IsInCombat()
		If dakeyras.GetSitState() == 0 && !dakeyras.IsInDialogueWithPlayer()
			Debug.Trace("ZFW: Dakeyras is not sitting (" + RogueRef.GetDistance(SeatRef) + " from the seat): seated again")
			SeatRogue()                         ; whatever stood him up (a 3D reset, a shove, a slide down the rock): back on it
		EndIf
		ApplyDakeyrasFace()
		EnsureGoatee(dakeyras)
		EnsureGear(dakeyras)
		EnsurePerks(dakeyras)
		If !RogueTraced                         ; what the AI makes of a seat with no navmesh under it
			RogueTraced = True
			Actor rogue = RogueRef as Actor
			Debug.Trace("ZFW: the Rogue at " + RogueRef.GetPositionX() + ", " + RogueRef.GetPositionY() + ", " + RogueRef.GetPositionZ() + "; sit state " + rogue.GetSitState() + " (3 = sitting), " + RogueRef.GetDistance(SeatRef) + " from the seat, package " + rogue.GetCurrentPackage() + ", disabled " + RogueRef.IsDisabled() + "/" + SeatRef.IsDisabled() + ", linked " + (RogueRef.GetLinkedRef() == SeatRef))
		EndIf
	EndIf
	RoguePlaced = ROGUE_VERSION
EndFunction

Function ApplyDakeyrasFace()
	{RaceMenu puts the curator's preset on him, once per DAKEYRAS_FACE_VERSION, while his 3D is loaded (the head is
	 rebuilt in place). CharGen.psc warns against LoadCharacterPreset on NPCs because it changes the actor base for
	 good; he is unique and that is the point. Logged either way.}
	If RogueRef == None || FaceApplied == DAKEYRAS_FACE_VERSION || !RogueRef.Is3DLoaded()
		Return
	EndIf
	ColorForm hair = Game.GetFormFromFile(DAKEYRAS_HAIR_ID, PLUGIN_FILE) as ColorForm
	Bool ok = CharGen.LoadCharacterPresetEx(RogueRef as Actor, DAKEYRAS_PRESET, hair, -1)
	Debug.Trace("ZFW: Dakeyras takes the preset '" + DAKEYRAS_PRESET + "': " + ok + " (version " + DAKEYRAS_FACE_VERSION + ")")
	If ok
		FaceApplied = DAKEYRAS_FACE_VERSION
		(RogueRef as Actor).QueueNiNodeUpdate()
		Utility.Wait(2.0)                       ; the head rebuild resets his 3D and stands him up (traced 22:30: 154 units off, sit state 0)
		SeatRogue()
		EnsureGoatee(RogueRef as Actor)
	EndIf
EndFunction

Function EnsureGoatee(Actor akDakeyras)
	{The preset's goatee through the engine's own head-part call (RaceMenu's preset load dropped it twice): acts only
	 when his facial-hair part is not the goatee, and logs when it does.}
	HeadPart goatee = Game.GetFormFromFile(GOATEE_ID, "Beards of Power.esp") as HeadPart
	If goatee == None
		Debug.Trace("ZFW: no goatee form (Beards of Power.esp 0x974)")
		Return
	EndIf
	ActorBase base = akDakeyras.GetActorBase()
	Int i = base.GetIndexOfHeadPartByType(4)
	HeadPart worn = None
	If i >= 0
		worn = base.GetNthHeadPart(i)
	EndIf
	If worn != goatee
		akDakeyras.ChangeHeadPart(goatee)
		akDakeyras.QueueNiNodeUpdate()
		Debug.Trace("ZFW: Dakeyras' facial hair was " + worn + " (slot " + i + " of " + base.GetNumHeadParts() + "): the goatee " + goatee + " set")
	EndIf
EndFunction

Function EnsureGear(Actor akDakeyras)
	{His gear, once per GEAR_VERSION, by FormID so the plugin masters nothing new. Version 4: the dagger in his right hand
	 (prevent-removal), 30 bullets in his pockets, and the pistol as an IED custom display hung on the hip holster node
	 MOV ZenPistolRight - not an equipped weapon: a sheathed staff-type weapon sits on WeaponStaff, and on him neither
	 IED's placement nor RaceMenu's node destination ever moved that node (probes 2026-11-20 01:43-02:03: the holster
	 node is on his skeleton at the hip with none of IED's offset, so IED's gear positioning skips him; cause unknown).}
	Weapon pistol = Game.GetFormFromFile(0x838, "AdventurerFlintlockPack.esp") as Weapon
	MiscObject bullets = Game.GetFormFromFile(0x800, "Zenderal - Flintlock Overhaul.esp") as MiscObject
	Weapon dagger = Game.GetFormFromFile(0x019E7F, "Skyrim.esm") as Weapon
	If GearApplied == GEAR_VERSION
		If dagger != None && akDakeyras.GetEquippedWeapon(False) != dagger && akDakeyras.GetItemCount(dagger) > 0 && !akDakeyras.IsInCombat()
			akDakeyras.EquipItemEx(dagger, 1, True, False)
		EndIf
		ProbeHolster(akDakeyras)
		Return
	EndIf
	If pistol != None
		akDakeyras.UnequipItem(pistol, False, True)
		akDakeyras.RemoveItem(pistol, 99, True)   ; versions 1-3 carried and wore it: off the back
		NiOverride.RemoveNodeDestination(akDakeyras, False, False, "WeaponStaff")
		NiOverride.RemoveNodeDestination(akDakeyras, False, False, "WeaponStaffLeft")
		IED.RemoveActorBlock(akDakeyras, PLUGIN_FILE)
	EndIf
	If dagger != None
		If akDakeyras.GetItemCount(dagger) < 1
			akDakeyras.AddItem(dagger, 1, True)
		EndIf
		akDakeyras.EquipItemEx(dagger, 1, True, False)     ; right hand, prevent removal
	EndIf
	If bullets != None && akDakeyras.GetItemCount(bullets) < 30
		akDakeyras.AddItem(bullets, 30 - akDakeyras.GetItemCount(bullets), True)
	EndIf
	Bool shown = False
	If pistol != None
		IED.DeleteAllActor(akDakeyras, PLUGIN_FILE)
		shown = IED.CreateItemActor(akDakeyras, PLUGIN_FILE, "DakeyrasPistol", False, pistol, False, "ZenPistolRight")   ; the gear node at the chain's end (CME -> MOV -> ZenPistolRight)
		If !shown
			shown = IED.CreateItemActor(akDakeyras, PLUGIN_FILE, "DakeyrasPistol", False, pistol, False, "MOV ZenPistolRight")
			Debug.Trace("ZFW: custom item on ZenPistolRight refused; on MOV ZenPistolRight: " + shown)
		EndIf
		If !shown
			shown = IED.CreateItemActor(akDakeyras, PLUGIN_FILE, "DakeyrasPistol", False, pistol, False, "WeaponAxeLeft")   ; a vanilla gear node at the left hip, to learn whether the API works on him at all
			Debug.Trace("ZFW: custom item on a vanilla hip node (WeaponAxeLeft): " + shown)
		EndIf
		IED.Evaluate(akDakeyras)
	EndIf
	GearApplied = GEAR_VERSION
	Debug.Trace("ZFW: Dakeyras' gear (version " + GEAR_VERSION + "): dagger " + dagger + " in the right hand " + (akDakeyras.GetEquippedWeapon(False) == dagger) + ", bullets " + akDakeyras.GetItemCount(bullets) + ", pistol display on MOV ZenPistolRight created " + shown)
EndFunction

Bool HolsterProbed = False
Bool HolsterRebuilt = False

Function ProbeHolster(Actor akDakeyras)
	{Once per load: do the IED holster nodes exist on his skeleton, and where does the sheathed-staff node sit against
	 them and his pelvis? (The pistol hung on his back through three builds while enemies' pistols holster.)}
	If HolsterProbed
		Return
	EndIf
	HolsterProbed = True
	String nodes = ""
	String[] names = new String[6]
	names[0] = "WeaponStaff"
	names[1] = "WeaponStaffLeft"
	names[2] = "MOV ZenPistolRight"
	names[3] = "MOV ZenPistolLeft"
	names[4] = "MOV BOLTXP32"
	names[5] = "NPC Pelvis [Pelv]"
	Int i = 0
	While i < names.Length
		If NetImmerse.HasNode(akDakeyras, names[i], False)
			nodes += names[i] + " (" + (NetImmerse.GetNodeWorldPositionX(akDakeyras, names[i], False) - akDakeyras.GetPositionX()) as Int + ", " + (NetImmerse.GetNodeWorldPositionY(akDakeyras, names[i], False) - akDakeyras.GetPositionY()) as Int + ", " + (NetImmerse.GetNodeWorldPositionZ(akDakeyras, names[i], False) - akDakeyras.GetPositionZ()) as Int + "); "
		Else
			nodes += names[i] + " MISSING; "
		EndIf
		i += 1
	EndWhile
	Debug.Trace("ZFW: Dakeyras' holster nodes (offsets from his position): " + nodes + "right hand " + akDakeyras.GetEquippedWeapon(False) + ", left hand " + akDakeyras.GetEquippedWeapon(True) + ", weapons drawn " + akDakeyras.IsWeaponDrawn() + ", ghost " + akDakeyras.IsGhost())
EndFunction

Function HolsterPistol(Actor akDakeyras)
	{Retired 2026-11-20 (versions 2-3: NiOverride node destinations, IED blocked, a 3D rebuild - the node never moved);
	 the pistol is an IED custom display now (EnsureGear). Kept so an older save's destinations are cleared once.}
	If NiOverride.GetNodeDestination(akDakeyras, False, False, "WeaponStaff") != ""
		NiOverride.RemoveNodeDestination(akDakeyras, False, False, "WeaponStaff")
		NiOverride.RemoveNodeDestination(akDakeyras, False, False, "WeaponStaffLeft")
		NiOverride.UpdateAllReferenceTransforms(akDakeyras)
	EndIf
EndFunction

Function EnsurePerks(Actor akDakeyras)
	{The Trickster tree's bow perks and the Blade Dancer tree, once per PERKS_VERSION (Skyrim.esm forms: the list's
	 winning versions, EGO's and the Perk Overhaul's, apply).}
	If PerksApplied == PERKS_VERSION
		Return
	EndIf
	Int[] ids = new Int[26]
	ids[0] = 0x069CD2                           ; Trickster: Concentration
	ids[1] = 0x069CD5                           ; Rapid Shot
	ids[2] = 0x069CF0                           ; Strong Bowstring I
	ids[3] = 0x085AB5                           ; Strong Bowstring II
	ids[4] = 0x069CEA                           ; Fatal Shot I
	ids[5] = 0x085AB2                           ; Fatal Shot II
	ids[6] = 0x066867                           ; Eagle Eye
	ids[7] = 0x069CED                           ; Master of the Bowstring
	ids[8] = 0x069CD4                           ; Ranger
	ids[9] = 0x069CEE                           ; Shadow Player
	ids[10] = 0x069D4E                          ; Blade Dancer: Mercenary I
	ids[11] = 0x07BCD5                          ; Mercenary II
	ids[12] = 0x069D4F                          ; Combat Stance (Relentless Strike)
	ids[13] = 0x069D51                          ; Carnage
	ids[14] = 0x069D52                          ; Blade Master
	ids[15] = 0x069D53                          ; Bone Breaker
	ids[16] = 0x069D55                          ; Vortex Blades
	ids[17] = 0x069D56                          ; Bypass Defenses
	ids[18] = 0x069D57                          ; Critical Hit I
	ids[19] = 0x082062                          ; Critical Hit II
	ids[20] = 0x069D58                          ; Sprint Thrust
	ids[21] = 0x069D59                          ; Calm Hand
	ids[22] = 0x069D5A                          ; Double Vortices I
	ids[23] = 0x0855C8                          ; Double Vortices II
	ids[24] = 0x069D5C                          ; Savage Blow
	ids[25] = 0x069D5D                          ; Stunning Blow
	Int n = 0
	Int i = 0
	While i < ids.Length
		Perk p = Game.GetFormFromFile(ids[i], "Skyrim.esm") as Perk
		If p != None
			akDakeyras.AddPerk(p)
			n += 1
		EndIf
		i += 1
	EndWhile
	PerksApplied = PERKS_VERSION
	Debug.Trace("ZFW: Dakeyras' perks (version " + PERKS_VERSION + "): " + n + " of " + ids.Length + " added")
EndFunction

Function DakeyrasFace(Int aiMode)
	{Console: "cqf ZFW_Arena DakeyrasFace 1" puts the preset on him again; "... 2" exports the PLAYER's head (RaceMenu's
	 Export Head: SKSE/Plugins/CharGen/Dakeyras.nif + .dds) for tools/04 to install as his facegen files.}
	If aiMode == 2
		CharGen.ExportHead("Dakeyras")
		Debug.Notification("Your head is exported as Dakeyras (SKSE/Plugins/CharGen)")
		Debug.Trace("ZFW: the player's head exported as Dakeyras")
	Else
		FaceApplied = 0
		ApplyDakeyrasFace()
	EndIf
EndFunction

Function SeatRogue()
	If RogueRef.GetLinkedRef() != SeatRef
		PO3_SKSEFunctions.SetLinkedRef(RogueRef, SeatRef)   ; the sit package has no target without it
	EndIf
	RogueRef.MoveTo(SeatRef)
	RogueRef.SetAngle(0.0, 0.0, ROGUE_ANGLE)
	(RogueRef as Actor).EvaluatePackage()
EndFunction

Function ReturnToRogue()
	{The player back on the ground in front of Dakeyras: 200 units the way he faces, where the cell's LAND is 1266,
	 so 15 above it (the ground rises to the south-west: the seat is only 12 above the LAND there).}
	EnsureGuide()
	If RogueRef != None
		PlayerRef.MoveTo(RogueRef)
		PlayerRef.SetPosition(ROGUE_X + 200.0 * Math.sin(ROGUE_ANGLE), ROGUE_Y + 200.0 * Math.cos(ROGUE_ANGLE), ROGUE_Z + 3.4)
		PlayerRef.SetAngle(0.0, 0.0, ROGUE_ANGLE + 180.0)
	EndIf
EndFunction

Function RogueTake(ObjectReference akSpeaker)
	{The Rogue's "Take me to the Fog Wood." (ZFW_RogueTake, after his line).}
	If Busy || Running
		Return
	EndIf
	If Immortal()           ; the refusal INFO normally answers instead; this catches a stale global
		Debug.MessageBox("The fog wants something it can take. Turn god mode off first.")
		Return
	EndIf
	StartRun()
EndFunction

Function OnGameLoaded()
	{From the player alias, every load.}
	If !Spawned || !Drops || !Chests || (!Running && Spawned.Length < SLOTS)   ; never compare an array to None: a fatal cast error aborts the function
		OnInit()                                ; also grows the arrays of a save made with a smaller version
	EndIf
	RogueTraced = False
	HolsterProbed = False
	HolsterRebuilt = False
	EnsureGuide()
	If Running
		Float now = Utility.GetCurrentRealTime()
		InTick = False
		Busy = False                            ; a save made inside StartRun/EndRun kept it: every tick and the stone returned at once
		TickStarted = 0.0
		Placing = False
		Wiping = False                          ; the worker thread did not survive the load
		RegisterForModEvent("ZFW_Wipe", "OnWipe")
		If Manifesting
			ManifestStarted = now               ; the old session's stamp never timed out (the clock restarts at 0 each launch): every
		EndIf                                   ; tick returned early, no wave came and the stone's call was ignored (users, 2026-12-07)
		If NextWaveAt > now + NEXT_WAVE_DELAY
			NextWaveAt = now + NEXT_WAVE_DELAY  ; a stamp from the old clock waited minutes between waves
		EndIf
		LastKillAt = now
		LastGatherAt = 0.0
		CorpseWipeAt = now
		Debug.Trace("ZFW: loaded mid-run: wave " + Wave + ", active " + WaveActive + ", manifesting " + Manifesting + ", gather asked " + GatherAsked + ", " + CountAlive() + " on the books; the clocks are rebased")
		FriendlyFire(True)
		RegisterForMenu("Console")
		If RunMusicOn && WaveMusic != None
			WaveMusic.Remove()                  ; a load mid-run: the music stack is not trusted across it, so off and on
			WaveMusic.Add()                     ; again, once (the wave music first, the boss type above it)
		EndIf
		If BossMusicOn
			MusicType theme = BossTheme
			If theme == None
				theme = LightbornMusic
			EndIf
			If theme != None
				theme.Remove()
				theme.Add()
			EndIf
		EndIf
		RegisterForSingleUpdate(1.0)
	Else
		BossMusic(False)
		RunMusic(False)
		RemoveBlessings()                   ; an older save's blessing goes (2026-12-08 night)
		RegisterForSingleUpdate(IDLE_TICK)
	EndIf
EndFunction

Event OnMenuOpen(String asMenu)
	{The console opening during a run ends it (every command, god mode included, goes through it) - unless the
	 curator's dev plugin is loaded (DevMode). The dialogue menu opening refreshes the god-mode global before a topic
	 is picked (an INFO's conditions run at the pick).}
	If asMenu == "Dialogue Menu"
		UpdateGodMode()
	ElseIf asMenu == "Console" && Running && !Busy && !DevMode()
		EndNote = "The fog does not answer to the console. "
		EndRun(False)
	EndIf
EndEvent

Bool Function NeedsRestart()
	Return !Running && QuestVersion != None && (QuestVersion.GetValue() as Int) < QUEST_VERSION
EndFunction

Function PrepareRestart()
	{Called by the stone right before it stops and starts the quest: keeps the placed stone, stamps the version.}
	Persist.Revert()
	If RogueRef != None
		Persist.AddForm(RogueRef)
	EndIf
	If SeatRef != None
		Persist.AddForm(SeatRef)
	EndIf
	QuestVersion.SetValue(QUEST_VERSION)
	HideBanner()
EndFunction

Function FriendlyFire(Bool abOff)
	{For the run, allies never turn on each other over stray hits; the settings are not saved, so a load re-applies.}
	If abOff
		If SavedFriendHits < 0
			SavedFriendHits = Game.GetGameSettingInt("iFriendHitCombatAllowed")
			SavedFriendHitsNC = Game.GetGameSettingInt("iFriendHitNonCombatAllowed")
		EndIf
		Game.SetGameSettingInt("iFriendHitCombatAllowed", FRIEND_HITS)
		Game.SetGameSettingInt("iFriendHitNonCombatAllowed", FRIEND_HITS)
	ElseIf SavedFriendHits >= 0
		Game.SetGameSettingInt("iFriendHitCombatAllowed", SavedFriendHits)
		Game.SetGameSettingInt("iFriendHitNonCombatAllowed", SavedFriendHitsNC)
		SavedFriendHits = -1
	EndIf
EndFunction

Function StoneActivated(ObjectReference akStone)
	If Busy
		Return
	EndIf
	If Running || PlayerRef.GetWorldSpace() == FogWoodWorld
		If Running && RunMsg != None
			RunStatus(akStone)
			Int choice = RunMsg.Show()
			If choice == 0
				GatherToStone(akStone)
			ElseIf choice == 1
				EndRun(False)
			EndIf
		ElseIf LeaveMsg.Show() == 0
			If Running
				EndRun(False)                   ; a save from before RunMsg existed, until the quest restarts
			Else
				ExitToStone()                   ; came in by other means (console): just the way out
			EndIf
		EndIf
	Else
		If EnterMsg.Show() == 0
			If Immortal()
				Debug.MessageBox("The fog will not take an immortal. Turn god mode off first.")
			else
				StartRun()
			EndIf
		EndIf
	EndIf
EndFunction

Function RunStatus(ObjectReference akStone)
	{One line of the run's state on the stone's activation (notification + log), so a player can report a dead wave
	 without a log (2026-12-07): the wave, the books, how many have 3D, how many are disabled, the nearest, the clocks.}
	Int listed = 0
	Int loaded = 0
	Int disabled = 0
	Float nearest = -1.0
	Int i = 0
	While i < Spawned.Length
		Actor a = Spawned[i]
		If a != None && !a.IsDead()
			listed += 1
			If a.Is3DLoaded()
				loaded += 1
			EndIf
			If a.IsDisabled()
				disabled += 1
			EndIf
			Float d = a.GetDistance(PlayerRef)
			If nearest < 0.0 || d < nearest
				nearest = d
			EndIf
		EndIf
		i += 1
	EndWhile
	Float now = Utility.GetCurrentRealTime()
	String line = "Wave " + Wave + ": " + listed + " listed, " + loaded + " loaded, " + disabled + " disabled, nearest " + (nearest as Int)
	If !WaveActive
		line += "; next wave in " + ((NextWaveAt - now) as Int) + " s"
	EndIf
	If Manifesting
		line += "; a god emerges (" + ((now - ManifestStarted) as Int) + " s)"
	EndIf
	If Placing
		line += "; placing (" + ((now - PlacingStarted) as Int) + " s)"
	EndIf
	If Wiping
		line += "; wiping (" + WipeStep + ", " + ((now - WipeStarted) as Int) + " s)"
	EndIf
	If HungCount > 0
		line += "; " + HungCount + " hung"
	EndIf
	Debug.Notification(line)
	Debug.Trace("ZFW status (build " + BUILD + ", stone " + akStone + "): " + line + "; active " + WaveActive + ", busy " + Busy + ", in tick " + InTick + ", gather asked " + GatherAsked)
EndFunction

Function StartRun()
	Busy = True
	Running = True
	WaveActive = False
	Wave = 0
	CorpseCount = 0
	LastTheme = None
	TraceBudget = TRACE_BUDGET
	If !Drops
		Drops = new ObjectReference[128]
		OldDrops = new ObjectReference[128]
	EndIf
	If !Chests
		Chests = new ObjectReference[32]
	EndIf
	If !LastX || !FarFor
		LastX = new Float[40]
		LastY = new Float[40]
		StillFor = new Int[40]
		FarFor = new Int[40]
	EndIf
	If !Doomed
		Doomed = new Actor[120]
	EndIf
	ChestCount = 0
	CacheUsed = new Bool[40]
	If !LanternMarkers
		LanternMarkers = new Int[3]
	EndIf
	If !Lanterns
		Lanterns = new ObjectReference[3]       ; a save from before the lanterns ("Cannot cast from None to ObjectReference[]", 2026-11-20)
	EndIf
	LanternMarkers[0] = -1
	LanternMarkers[1] = -1
	LanternMarkers[2] = -1
	DarkTier = -1
	LightbornRef = None
	LightbornKind = -1
	LightbornRef2 = None
	LightbornKind2 = -1
	RemoveBlessings()                       ; 2026-12-08 night: no run starts with a blessing from an older save
	CurrentWave.SetValue(0)
	ArenaFaction.SetAlly(ArenaFaction, True, True)    ; the record says so too; members of one faction are not allies by default
	FillUnsent()
	FriendlyFire(True)
	EndNote = ""
	Manifesting = False
	BossMusic(False)
	RunMusic(False)
	RegisterForMenu("Console")                  ; curator, 2026-11-06: no console and no god mode during a run
	EPRank = PlayerRef.GetFactionRank(EPFaction)
	PlayerRef.RemoveFromFaction(EPFaction)
	PlayerRef.GetActorBase().SetEssential(True)
	PlayerRef.SetNoBleedoutRecovery(False)
	Game.FadeOutGame(True, True, 0.0, 1.0)
	Utility.Wait(1.0)
	PlayerRef.MoveTo(EntryMarker)
	ApplyDarkness(1)
	Utility.Wait(1.0)
	Game.FadeOutGame(False, True, 0.0, 1.5)
	RunMusic(True)                              ; Bloodthirst from the first fight on (its track waits for combat)
	PlaceChests(CHESTS_AT_START)
	ShowBanner(OBJ_START)
	PlaceStoneBeacon()
	Placing = False
	Wiping = False
	DropsAsked = False
	GroundAsked = False
	ToWipeCount = 0
	TickStep = ""
	TickRef = None
	HungRefs = new ObjectReference[8]
	HungSteps = new String[8]
	HungCount = 0
	RegisterForModEvent("ZFW_Wipe", "OnWipe")
	Debug.Trace("ZFW: run started: script build " + BUILD + ", co-op plugin " + Game.IsPluginInstalled("SkyrimTogether.esp") + ", dev plugin " + Game.IsPluginInstalled(DEV_PLUGIN_FILE) + ", " + SpawnMarkers.Length + " spawn markers, " + CacheMarkers.Length + " cache markers, tier 1 themes " + Tier1.GetSize() + ", in the wood " + (PlayerRef.GetWorldSpace() == FogWoodWorld) + ", " + Spawned.Length + " slots")
	If DevMode()
		Debug.Notification("Fog Wood dev mode: console and god mode allowed")
		Debug.Trace("ZFW: dev mode (" + DEV_PLUGIN_FILE + " loaded, ZFW_DevMode 1): the console does not end this run and god mode is not refused")
	EndIf
	NextWaveAt = Utility.GetCurrentRealTime() + FIRST_WAVE_DELAY
	InTick = False
	Busy = False
	RegisterForSingleUpdate(1.0)
EndFunction

Function EndRun(Bool abDied)
	If !Running || Busy
		Return
	EndIf
	Busy = True
	Running = False
	WaveActive = False
	Manifesting = False
	Placing = False
	RunMusic(False)
	UnregisterForMenu("Console")
	HideBanner()
	Game.FadeOutGame(True, True, 0.0, 1.0)
	Utility.Wait(1.0)
	ClearSpawns()
	ClearCorpses(True)
	ClearDrops()
	ClearChests()
	ClearLanterns()
	ClearStoneBeacon()
	LightbornCleanup()
	RemoveBlessings()
	ReleaseDarkness()
	FriendlyFire(False)
	PlayerRef.StopCombat()
	PlayerRef.RestoreActorValue("Health", 100000.0)
	PlayerRef.RestoreActorValue("Magicka", 100000.0)
	PlayerRef.RestoreActorValue("Stamina", 100000.0)
	ReturnToRogue()
	PlayerRef.AddToFaction(EPFaction)
	If EPRank > 0
		PlayerRef.SetFactionRank(EPFaction, EPRank)
	EndIf
	PlayerRef.GetActorBase().SetEssential(False)
	Utility.Wait(1.0)
	Game.FadeOutGame(False, True, 0.0, 1.5)
	DeleteDoomed()                              ; the bodies ClearSpawns()/ClearCorpses() disabled two seconds ago
	Int best = BestWave.GetValue() as Int
	If abDied
		Debug.MessageBox(EndNote + "The fog releases you. You fell on wave " + Wave + ".\nBest: wave " + best + ".")
	Else
		Debug.MessageBox(EndNote + "You leave the Fog Wood on wave " + Wave + ".\nBest: wave " + best + ".")
	EndIf
	EndNote = ""
	CurrentWave.SetValue(0)
	Busy = False
EndFunction

Function ExitToStone()
	Busy = True
	Game.FadeOutGame(True, True, 0.0, 1.0)
	Utility.Wait(1.0)
	ReturnToRogue()
	Utility.Wait(1.0)
	Game.FadeOutGame(False, True, 0.0, 1.5)
	Busy = False
EndFunction

Event OnUpdate()
	If !Running
		EnsureGuide()                           ; the Rogue back on his seat, and his sit state traced once he is loaded
		RegisterForSingleUpdate(IDLE_TICK)
		Return
	EndIf
	RegisterForSingleUpdate(1.0)                ; FIRST: an error anywhere below used to end the loop, and with it the waves
	                                            ; (a tester cleared wave 2 and nothing more came, 2026-11-07)
	Float now = Utility.GetCurrentRealTime()
	If InTick
		If now - TickStarted < TICK_TIMEOUT
			Return                              ; the previous tick is still running (placing a wave takes seconds)
		EndIf
		Debug.Trace("ZFW: a tick did not finish in " + TICK_TIMEOUT + " s at " + TickStep + " on " + TickRef + " (wave " + Wave + "); the loop takes over, and that is never touched again")
		Debug.Notification("The fog stumbled (" + TickStep + ") and goes on.")
		RememberHung(TickStep, TickRef)
	EndIf
	InTick = True                               ; Papyrus runs every event on its own thread: without this flag the tick
	TickStarted = now                           ; that arrived while SpawnWave was still placing saw no active wave and
	Tick()                                      ; started a second theme on top of the first (curator, 2026-11-09)
	InTick = False
EndEvent

Function Tick()
	{One second of the run. Never two at once: OnUpdate's InTick guard.}
	If Wiping && Utility.GetCurrentRealTime() - WipeStarted > WIPE_TIMEOUT
		Debug.Trace("ZFW: the wipe did not finish in " + WIPE_TIMEOUT + " s at " + WipeStep + " on " + WipeRef + "; abandoned, and that is never touched again")
		RememberHung(WipeStep, WipeRef)
		Wiping = False
	EndIf
	If Busy
		Return
	EndIf
	StartWipe(0)                                ; whatever Doom/DoomRef queued, and the asks: on the worker, never on this thread
	If PlayerRef.GetWorldSpace() != FogWoodWorld
		EndRun(False)                           ; the player left by other means
		Return
	EndIf
	If Immortal()
		EndNote = "The fog will not take an immortal. "
		EndRun(False)
		Return
	EndIf
	TickStep = "beacon"
	TickRef = None
	PlaceStoneBeacon()                          ; idempotent: back if a load or a cell purge took it
	If Outside(PlayerRef)
		Debug.Notification("The fog turns you back.")
		PlayerRef.MoveTo(EntryMarker)
	EndIf
	If PlayerRef.IsBleedingOut() || PlayerRef.GetActorValue("Health") <= 0.0
		EndRun(True)                            ; fallback for the alias's OnEnterBleedout (Enderal has no health regen, so nobody gets up)
		Return
	EndIf
	If Manifesting
		If Utility.GetCurrentRealTime() - ManifestStarted < MANIFEST_TIMEOUT
			Return                              ; the god is still emerging: no clear, no gather, no next wave (wave 10 -> 11 skip, 2026-11-20)
		EndIf
		Debug.Trace("ZFW: a manifestation did not finish in " + MANIFEST_TIMEOUT + " s; the loop takes over")
		Manifesting = False
	EndIf
	If GatherAsked
		GatherAsked = False
		If WaveActive && GatherStone != None
			TickStep = "GatherAll"
			GatherAll(GatherStone)
		Else
			Debug.Trace("ZFW: the stone called between waves: the next wave comes")
			Debug.Notification("Nothing stands in the fog. The next wave comes.")
			NextWaveAt = Utility.GetCurrentRealTime() + FORCED_WAVE_DELAY
		EndIf
		GatherStone = None
	EndIf
	If WaveActive
		TickStep = "ProcessDeaths"
		TickRef = None
		Int alive = ProcessDeaths()
		If alive == 0
			TickStep = "WaveCleared"
			WaveCleared()
		ElseIf LoadedCount == 0 && Utility.GetCurrentRealTime() - LastKillAt > NO_KILL_SECONDS && Utility.GetCurrentRealTime() - LastGatherAt > NO_KILL_SECONDS
			Debug.Trace("ZFW: wave " + Wave + ": " + alive + " on the books and none has 3D for " + (NO_KILL_SECONDS as Int) + " s: brought to the player and audited")
			TraceSpawns("unloaded")
			TickStep = "GatherLastFew"
			GatherLastFew(alive, True)
			LastGatherAt = Utility.GetCurrentRealTime()
		ElseIf alive <= LAST_FEW && Utility.GetCurrentRealTime() - LastKillAt > NO_KILL_SECONDS && Utility.GetCurrentRealTime() - LastGatherAt > NO_KILL_SECONDS
			Bool stalled = Utility.GetCurrentRealTime() - LastKillAt > STALL_SECONDS
			If StallTraces < 3
				StallTraces += 1
				Debug.Trace("ZFW: wave " + Wave + ": " + alive + " left, no kill for " + ((Utility.GetCurrentRealTime() - LastKillAt) as Int) + " s, stalled " + stalled)
				TraceSpawns("left")
			EndIf
			TickStep = "GatherLastFew"
			GatherLastFew(alive, stalled)
			LastGatherAt = Utility.GetCurrentRealTime()
		EndIf
	Else
		If CorpseCount > 0 && Utility.GetCurrentRealTime() >= CorpseWipeAt
			ClearCorpses()                      ; the ground is cleaned each wave (curator, 2026-11-09)
		EndIf
		If Placing && Utility.GetCurrentRealTime() - PlacingStarted > PLACE_TIMEOUT
			Debug.Trace("ZFW: wave " + Wave + "'s placing did not finish in " + PLACE_TIMEOUT + " s; the loop takes over")
			Placing = False
		EndIf
		If !Placing && Utility.GetCurrentRealTime() >= NextWaveAt
			DropsAsked = True                   ; the worker rotates the drops and sweeps the ground beside the placing
			GroundAsked = True
			ClearCorpses()
			TickStep = "SpawnWave"
			TickRef = None
			SpawnWave(Wave + 1)
		EndIf
	EndIf
EndFunction

Int Function ProcessDeaths()
	{Counts the living; a dead spawn is stripped, drops its loot once, leaves its alias and joins the corpse list;
	 a live one is kept on the player.}
	Int alive = 0
	LoadedCount = 0
	Int i = 0
	While i < Spawned.Length
		Actor a = Spawned[i]
		If a != None
			If a.IsDead()
				LastKillAt = Utility.GetCurrentRealTime()
				If RemembranceEffect != None && PlayerRef.HasMagicEffect(RemembranceEffect)
					PlayerRef.RestoreActorValue("Health", LB_HEALTH_ON_KILL * PlayerRef.GetBaseActorValue("Health"))
				EndIf
				TickRef = a
				TickStep = "GiveDrops"
				If !IsHung(a)
					GiveDrops(a, SpawnedElite[i], SpawnedBoss[i])
				EndIf
				TickStep = "ProcessDeaths"
				ClearSlot(i)
				If CorpseCount < Corpses.Length
					Corpses[CorpseCount] = a
					CorpseCount += 1
				EndIf
				Spawned[i] = None
			Else
				alive += 1
				If a.Is3DLoaded()
					LoadedCount += 1
				EndIf
				If a.IsDisabled()
					a.Enable()                  ; 2026-12-07: a spawn a save or an error left disabled stands invisible and never dies
					If TraceBudget > 0
						TraceBudget -= 1
						Debug.Trace("ZFW: " + a.GetDisplayName() + " (" + a + ") was disabled on the books: enabled")
					EndIf
				EndIf
				If a.GetActorValue("Health") > 0.0 ; dying: StartCombat on it only logs an error
					If a == LightbornRef && !WoundedSaid && a.GetActorValuePercentage("Health") < 0.5
						WoundedSaid = True
						SayLine(a, 2, TopicWounded)
					ElseIf a == LightbornRef2 && !WoundedSaid2 && a.GetActorValuePercentage("Health") < 0.5
						WoundedSaid2 = True
						SayLine(a, 2, TopicWounded)
					EndIf
					TickRef = a
					TickStep = "watch"
					If !IsHung(a)
						If Outside(a)               ; knocked through the edge wall: the player cannot follow
							Relocate(a)
						EndIf
						Refocus(a)
						WatchStuck(a, i)
						WatchFar(a, i)
					EndIf
					TickStep = "ProcessDeaths"
				EndIf
			EndIf
		EndIf
		i += 1
	EndWhile
	Return alive
EndFunction

Function GiveDrops(Actor akCorpse, Bool abElite, Bool abBoss)
	{Locks the corpse against looting, then drops the loot on the ground beside it, where it can be picked up without
	 opening a corpse in the middle of a horde. RemoveAllItems did the locking in the first builds and took the worn
	 armour with it: dismembered bandits lay naked (curator, 2026-11-06; traced to this line by the DF session).}
	akCorpse.BlockActivation(True)
	If abBoss || abElite || Utility.RandomFloat(0.0, 1.0) < AMMO_CHANCE
		Int n = Utility.RandomInt(4, 8)
		If abBoss
			n = 12
		EndIf
		Form shot = PO3_SKSEFunctions.GetEquippedAmmo(PlayerRef)
		If shot != None
			Drop(akCorpse, shot, n)
		EndIf
		Form bullet = PistolBullet()
		If bullet != None && bullet != shot
			Drop(akCorpse, bullet, n)
		EndIf
	EndIf
	Int tier = PotionTier()
	If abBoss
		Drop(akCorpse, HealthPotions.GetAt(tier), 2)
		Drop(akCorpse, Ambrosia, 1)
		Drop(akCorpse, ManaPotions.GetAt(tier), 1)
	ElseIf abElite
		Drop(akCorpse, HealthPotions.GetAt(tier), 1)
		If Utility.RandomFloat(0.0, 1.0) < 0.5
			Drop(akCorpse, Ambrosia, 1)
		EndIf
		If Utility.RandomFloat(0.0, 1.0) < 0.3
			Drop(akCorpse, ManaPotions.GetAt(tier), 1)
		EndIf
	ElseIf Utility.RandomFloat(0.0, 1.0) < REGULAR_POTION_CHANCE
		Drop(akCorpse, HealthPotions.GetAt(tier), 1)
	EndIf
EndFunction

Function Drop(ObjectReference akCorpse, Form akItem, Int aiCount)
	{Puts the item into the corpse and drops it out onto the ground; the dropped ref is remembered so the wood
	 is swept when the next wave comes.}
	If akItem == None
		Return
	EndIf
	akCorpse.AddItem(akItem, aiCount, True)
	ObjectReference dropped = akCorpse.DropObject(akItem, aiCount)
	If dropped != None && Drops && DropCount < Drops.Length
		Drops[DropCount] = dropped
		DropCount += 1
	EndIf
EndFunction

Int Function PotionTier()
	Int t = (Wave - 1) / POTION_TIER_WAVES
	If t < 0
		t = 0
	EndIf
	If t > HealthPotions.GetSize() - 1
		t = HealthPotions.GetSize() - 1
	EndIf
	Return t
EndFunction

Form Function PistolBullet()
	{The Flintlock Overhaul's bullet while the player carries any of its pistols (list 0x802).}
	FormList pistols = Game.GetFormFromFile(0x802, FLINTLOCK) as FormList
	If pistols != None && PlayerRef.GetItemCount(pistols) > 0
		Return Game.GetFormFromFile(0x800, FLINTLOCK)
	EndIf
	Return None
EndFunction

Function SpawnWave(Int aiWave)
	Wave = aiWave
	CurrentWave.SetValue(aiWave)
	Placing = True
	PlacingStarted = Utility.GetCurrentRealTime()
	If aiWave > BestWave.GetValue() as Int
		BestWave.SetValue(aiWave)
	EndIf
	ApplyDarkness(aiWave)
	TickStep = "PlaceLanterns"
	TickRef = None
	If !IsHungStep("PlaceLanterns")
		PlaceLanterns()
	EndIf
	TickStep = "SpawnWave"
	Int lb = LightbornWave(aiWave)
	If lb >= 0
		Int lb2 = LightbornPairWave(aiWave)
		SpawnLightborn(lb)
		If lb2 >= 0 && Running && Wave == aiWave
			AbilityBanner("lightborn_pair")
			SpawnLightborn(lb2, True)       ; the second god of the pair rises once the first has landed (2026-12-08 night)
		EndIf
		Placing = False
		Return
	EndIf
	FormList theme = PickTheme(TierFor(aiWave))
	FormList regulars = theme.GetAt(0) as FormList
	FormList elites = theme.GetAt(1) as FormList
	FormList bosses = theme.GetAt(2) as FormList
	If theme == None || regulars == None || regulars.GetSize() == 0
		Debug.Trace("ZFW: wave " + aiWave + ": no theme to spawn (tier " + TierFor(aiWave) + ", theme " + theme + ", regulars " + regulars + "); the next wave is tried in " + (NEXT_WAVE_DELAY as Int) + " s")
		Debug.Notification("The fog brought nothing: wave " + aiWave + " has no theme. Report this on the Discord with your Papyrus log.")
		NextWaveAt = Utility.GetCurrentRealTime() + NEXT_WAVE_DELAY
		Placing = False
		Return
	EndIf
	String shown = theme.GetAt(3).GetName()
	Float pack = (theme.GetAt(4) as GlobalVariable).GetValue()
	Bool bossWave = (aiWave % BOSS_EVERY) == 0
	Int count = FIRST_WAVE + WAVE_STEP * (aiWave - 1)
	If count > MAX_SPAWNS
		count = MAX_SPAWNS
	EndIf
	count = (count * pack) as Int
	If count < MIN_PACK
		count = MIN_PACK
	EndIf
	If bossWave
		count = 1 + count / 2
	EndIf
	Int nElites = 1 + (aiWave - 1) / ELITE_EVERY
	If nElites > MAX_ELITES
		nElites = MAX_ELITES
	EndIf
	If theme.GetSize() > 5                      ; 2026-12-07: a theme's own elite cap (tools/02 ELITE_CAP: Crystal Ghosts, Ice Storm monks
		GlobalVariable cap = theme.GetAt(5) as GlobalVariable   ; "maybe 1 or 2 as elites never an entire horde of them")
		If cap != None && nElites > cap.GetValue() as Int
			nElites = cap.GetValue() as Int
		EndIf
	EndIf
	If nElites > count - 1
		nElites = count - 1
	EndIf
	Int[] order = ShuffledMarkers()
	Int nMarkers = SpawnMarkers.Length
	String bossName = ""
	Int placed = 0
	Int i = 0
	While i < count && i < Spawned.Length
		If !Running || Busy
			Placing = False
			Return                              ; the run ended under us (alias bleedout, console): place no more
		EndIf
		ObjectReference marker = SpawnMarkers[order[i % nMarkers]]
		TickStep = "placing"
		TickRef = marker
		Bool boss = bossWave && i == 0
		Bool elite = !boss && i >= count - nElites
		FormList pool = regulars
		If boss
			pool = bosses
		ElseIf elite
			pool = elites
		EndIf
		ActorBase base = PickBase(pool)             ; a nested FormList in the pool (the Unsent) is one entry, picked inside
		; placed DISABLED: a live spawn runs its own AI with its own factions at once, and two species next
		; to each other were already fighting before Prepare reached them (a fight survives the faction change)
		Actor a = marker.PlaceAtMe(base, 1, False, True) as Actor
		If a == None && TraceBudget > 0
			TraceBudget -= 1
			Debug.Trace("ZFW: wave " + aiWave + ": nothing placed at marker " + marker + " from base " + base + " (pool " + pool + ", " + pool.GetSize() + " entries)")
		EndIf
		If a != None
			placed += 1
			If i >= nMarkers                    ; second and third spawn on a marker: spread them out
				a.SetPosition(marker.GetPositionX() + Utility.RandomFloat(-SPREAD, SPREAD), marker.GetPositionY() + Utility.RandomFloat(-SPREAD, SPREAD), marker.GetPositionZ())
			EndIf
			Prepare(a, elite, boss)
			If boss
				bossName = a.GetDisplayName()
			EndIf
			a.Enable()
			ReferenceAlias slot = GetAlias(i + 1) as ReferenceAlias
			If slot != None
				slot.ForceRefTo(a)                ; after Enable (2026-12-07): an alias without Allow Disabled takes no disabled reference
			EndIf
			a.IgnoreFriendlyHits()                ; again once the actor runs: set on a disabled actor it may not have taken
			a.RestoreActorValue("Health", 100000.0)
			a.StartCombat(PlayerRef)
			Spawned[i] = a
			SpawnedElite[i] = elite
			SpawnedBoss[i] = boss
			LastX[i] = a.GetPositionX()
			LastY[i] = a.GetPositionY()
			StillFor[i] = 0
			FarFor[i] = 0
		EndIf
		i += 1
	EndWhile
	If !Running || Busy
		Placing = False
		Return
	EndIf
	Debug.Trace("ZFW: wave " + aiWave + ": placed " + placed + " of " + count + " " + shown + " (regulars " + regulars.GetSize() + ", elites " + elites.GetSize() + ", bosses " + bosses.GetSize() + ") in " + ((Utility.GetCurrentRealTime() - PlacingStarted) as Int) + " s")
	If placed == 0
		Debug.Notification("The fog brought nothing: wave " + aiWave + " placed no enemies. Report this on the Discord with your Papyrus log.")
	EndIf
	Placing = False
	WaveActive = True
	LastKillAt = Utility.GetCurrentRealTime()
	LastGatherAt = 0.0
	StallTraces = 0
	GatherAsked = False
	If bossWave
		WaveSize.SetValue(count - 1)
	Else
		WaveSize.SetValue(count)
	EndIf
	Int idx = Themes.Find(theme)
	If idx >= 0 && bossWave
		ShowBanner(OBJ_BOSS0 + idx)
	ElseIf idx >= 0
		ShowBanner(OBJ_WAVE0 + idx)
	ElseIf bossWave
		Debug.Notification("Wave " + aiWave + ": " + bossName + " leads " + (count - 1) + " " + shown + ".")
	Else
		Debug.Notification("Wave " + aiWave + ": " + count + " " + shown + ", " + nElites + " elite.")
	EndIf
EndFunction

Function PlaceChests(Int aiCount)
	{Fogbound Caches: chests on random cache markers not used yet this run (every marker is a clear lattice vertex
	 at ground height), stocked with potions of the wave's tier, and remembered so the run's end sweeps them.}
	If !CacheUsed || CacheUsed.Length != CacheMarkers.Length
		CacheUsed = new Bool[40]
	EndIf
	Int i = 0
	While i < aiCount && ChestCount < Chests.Length
		Int pick = Utility.RandomInt(0, CacheMarkers.Length - 1)
		Int tries = 0
		While (CacheUsed[pick] || IsLanternMarker(pick)) && tries < CacheMarkers.Length
			pick = (pick + 1) % CacheMarkers.Length
			tries += 1
		EndWhile
		ObjectReference marker = CacheMarkers[pick]
		ObjectReference c = marker.PlaceAtMe(ChestBase, 1, False, True)
		If c != None
			c.SetPosition(marker.GetPositionX(), marker.GetPositionY(), marker.GetPositionZ())
			c.SetAngle(0.0, 0.0, marker.GetAngleZ())
			StockChest(c)
			c.Enable()
			Debug.Trace("ZFW: cache " + ChestCount + " at " + c.GetPositionX() + ", " + c.GetPositionY() + ", " + c.GetPositionZ())
			Chests[ChestCount] = c
			ChestCount += 1
			CacheUsed[pick] = True
		EndIf
		i += 1
	EndWhile
EndFunction

Function StockChest(ObjectReference akChest)
	{Health potions of the wave's tier, a chance of mana, stamina and Ambrosia, and one or two resistance potions.}
	Int tier = PotionTier()
	akChest.AddItem(HealthPotions.GetAt(tier), Utility.RandomInt(1, 2), True)
	If Utility.RandomFloat(0.0, 1.0) < 0.6
		akChest.AddItem(ManaPotions.GetAt(tier), 1, True)
	EndIf
	If Utility.RandomFloat(0.0, 1.0) < 0.4
		akChest.AddItem(StaminaPotion, 1, True)
	EndIf
	If Utility.RandomFloat(0.0, 1.0) < 0.4
		akChest.AddItem(Ambrosia, 1, True)
	EndIf
	Int n = Utility.RandomInt(1, 2)
	While n > 0
		akChest.AddItem(CachePotions.GetAt(Utility.RandomInt(0, CachePotions.GetSize() - 1)), 1, True)
		n -= 1
	EndWhile
EndFunction

Function ClearChests()
	{Deletes the caches. The fog's own stock goes with them; anything else in them is the player's, put there during
	 the run, and goes back to the player (a tester lost items left in the wood, 2026-11-07).}
	Int returned = 0
	Int i = 0
	While i < ChestCount
		If Chests[i] != None
			RemoveStock(Chests[i])
			If Chests[i].GetNumItems() > 0
				returned += Chests[i].GetNumItems()
				Chests[i].RemoveAllItems(PlayerRef, False, True)
			EndIf
			Chests[i].Disable()
			Chests[i].Delete()
			Chests[i] = None
		EndIf
		i += 1
	EndWhile
	ChestCount = 0
	If returned > 0
		Debug.Notification("The fog returns what you left in its caches.")
	EndIf
EndFunction

Function RemoveStock(ObjectReference akChest)
	{Takes every potion kind StockChest can put in a cache back out of it.}
	Int k = 0
	While k < HealthPotions.GetSize()
		akChest.RemoveItem(HealthPotions.GetAt(k), 999, True)
		k += 1
	EndWhile
	k = 0
	While k < ManaPotions.GetSize()
		akChest.RemoveItem(ManaPotions.GetAt(k), 999, True)
		k += 1
	EndWhile
	k = 0
	While k < CachePotions.GetSize()
		akChest.RemoveItem(CachePotions.GetAt(k), 999, True)
		k += 1
	EndWhile
	akChest.RemoveItem(StaminaPotion, 999, True)
	akChest.RemoveItem(Ambrosia, 999, True)
EndFunction

Function ShowBanner(Int aiObjective)
	{Shows one quest objective (the large centred quest-update text) and hides the one before it, so the journal
	 never piles them up. The <Global=...> tags read the quest instance's SNAPSHOT of each global, refreshed only by
	UpdateCurrentInstanceGlobal (every SureAI counter objective calls it); without it the tag stays unreplaced and the
	 HUD, a Scaleform text field, swallows it as markup with the rest of the line: the first test read "Wave ...".}
	UpdateCurrentInstanceGlobal(CurrentWave)
	UpdateCurrentInstanceGlobal(WaveSize)
	If ShownObjective >= 0 && ShownObjective != aiObjective
		SetObjectiveDisplayed(ShownObjective, False)
	EndIf
	HideAbility()
	SetObjectiveDisplayed(aiObjective, True, True)
	ShownObjective = aiObjective
EndFunction

Function HideBanner()
	If ShownObjective >= 0
		SetObjectiveDisplayed(ShownObjective, False)
	EndIf
	ShownObjective = -1
	HideAbility()
EndFunction

Function ShowAbility(Int aiObjective)
	{The large centred text for a Lightborn ability (curator, 2026-11-29, "like the wave text"): an objective of its own
	 (OBJ_ABILITY0 + n), displayed beside the wave's and hidden again when the next banner of either kind shows, so the
	 journal never piles them up. AbilityBanner(key), generated by tools/07, maps a key to its objective.}
	If ShownAbility >= 0 && ShownAbility != aiObjective
		SetObjectiveDisplayed(ShownAbility, False)
	EndIf
	SetObjectiveDisplayed(aiObjective, True, True)
	ShownAbility = aiObjective
EndFunction

Function HideAbility()
	If ShownAbility >= 0
		SetObjectiveDisplayed(ShownAbility, False)
	EndIf
	ShownAbility = -1
EndFunction

FormList Function PickTheme(FormList akTier)
	{A random theme of the tier, not the one just fought when the tier has more than one.}
	Int n = akTier.GetSize()
	FormList theme = akTier.GetAt(Utility.RandomInt(0, n - 1)) as FormList
	If n > 1 && theme == LastTheme
		theme = akTier.GetAt(Utility.RandomInt(0, n - 1)) as FormList
	EndIf
	LastTheme = theme
	Return theme
EndFunction

Function Prepare(Actor akActor, Bool abElite, Bool abBoss)
	{One faction for every spawn, friendly hits ignored, so they fight the player and not each other; no fleeing;
	 elites and bosses named and tougher.}
	akActor.RemoveFromAllFactions()
	akActor.AddToFaction(ArenaFaction)           ; the faction is Ally to ITSELF: members of one faction are not allies by default
	akActor.IgnoreFriendlyHits()
	Perk horde = Game.GetFormFromFile(ID_HORDE_PERK, PLUGIN_FILE) as Perk
	If horde != None
		akActor.AddPerk(horde)                   ; its own hits on the arena faction do nothing (mixed waves, 2026-12-08)
	EndIf
	akActor.SetActorValue("Aggression", 1.0)     ; enemies only (the player, through the faction); 2 attacks neutrals too
	akActor.SetActorValue("Confidence", 4.0)
	akActor.SetActorValue("Assistance", 0.0)     ; never join another spawn's fight: a stray hit stays a stray hit
	Float mult = 1.0
	If abBoss
		mult = BOSS_HEALTH
		akActor.SetDisplayName(akActor.GetDisplayName() + " of the Fog", True)
	ElseIf abElite
		mult = ELITE_HEALTH
		akActor.SetDisplayName("Elite " + akActor.GetDisplayName(), True)
	EndIf
	If mult != 1.0
		akActor.SetActorValue("Health", akActor.GetBaseActorValue("Health") * mult)
	EndIf
EndFunction

Function WatchStuck(Actor akActor, Int aiIndex)
	{Every second: a spawn that has not moved for STUCK_SECONDS while out of reach of the player is logged and put
	 back on a spawn marker, in combat with the player.}
	Float x = akActor.GetPositionX()
	Float y = akActor.GetPositionY()
	Float dx = x - LastX[aiIndex]
	Float dy = y - LastY[aiIndex]
	LastX[aiIndex] = x
	LastY[aiIndex] = y
	If dx * dx + dy * dy < STUCK_MOVE * STUCK_MOVE && akActor.GetDistance(PlayerRef) > STUCK_RANGE && !akActor.IsBleedingOut()
		StillFor[aiIndex] = StillFor[aiIndex] + 1
		If StillFor[aiIndex] >= STUCK_SECONDS
			StillFor[aiIndex] = 0
			If TraceBudget > 0
				TraceBudget -= 1
				Debug.Trace("ZFW stuck: " + akActor.GetDisplayName() + " (" + akActor + ") base " + akActor.GetBaseObject() + " at " + x + ", " + y + ", " + akActor.GetPositionZ() + "; combat state " + akActor.GetCombatState() + ", target " + akActor.GetCombatTarget() + ", weapon " + akActor.GetEquippedWeapon() + " / " + akActor.GetEquippedWeapon(True) + ", health " + akActor.GetActorValue("Health") + ", distance " + akActor.GetDistance(PlayerRef) + ", alerted " + akActor.IsAlerted() + ", AI " + akActor.IsAIEnabled() + "; moved onto a spawn marker")
			EndIf
			Relocate(akActor)
		EndIf
	Else
		StillFor[aiIndex] = 0
	EndIf
EndFunction

Function WatchFar(Actor akActor, Int aiIndex)
	{Every second: a spawn out of reach for FAR_SECONDS is brought to the player.}
	If akActor.GetDistance(PlayerRef) > FAR_RANGE
		FarFor[aiIndex] = FarFor[aiIndex] + 1
		If FarFor[aiIndex] >= FAR_SECONDS
			FarFor[aiIndex] = 0
			Relocate(akActor)
		EndIf
	Else
		FarFor[aiIndex] = 0
	EndIf
EndFunction

Bool Function Outside(ObjectReference akRef)
	Return Math.Abs(akRef.GetPositionX()) > BOUND || Math.Abs(akRef.GetPositionY()) > BOUND
EndFunction

Function GatherLastFew(Int aiAlive, Bool abStalled)
	{The wave's last few, out of reach for NO_KILL_SECONDS, are brought to the player. Stalled (no kill for
	 STALL_SECONDS): so is every remaining spawn that cannot see the player, however near (under the ground, behind
	 a wall; a boss in plain sight is left to its fight), and one bleeding out at 0 Health is killed outright.}
	Int i = 0
	While i < Spawned.Length
		Actor a = Spawned[i]
		If a != None && !a.IsDead() && !IsHung(a)
			TickRef = a
			If a.GetActorValue("Health") <= 0.0
				If abStalled
					Debug.Trace("ZFW: " + a.GetDisplayName() + " (" + a + ") bleeds out at 0 Health and will not die: killed")
					a.KillEssential(PlayerRef)
				EndIf
			ElseIf a.GetDistance(PlayerRef) > NO_KILL_RANGE || (abStalled && !a.HasLOS(PlayerRef))
				If TraceBudget > 0
					TraceBudget -= 1
					Debug.Trace("ZFW: gathering one of the last " + aiAlive + " (no kill for " + NO_KILL_SECONDS + " s)")
				EndIf
				Relocate(a)
			EndIf
		EndIf
		i += 1
	EndWhile
	If abStalled
		AuditSpawns("stalled", None)            ; 2026-12-07: what cannot be reached leaves the books, and the wave can end
	EndIf
EndFunction

Function WaveCleared()
	{The wave is over: the trace, a Lightborn's cleanup (no blessing since 2026-12-08 night), the banner, caches on a boss wave, the corpse wipe
	 and the next wave's timers. From the tick (ProcessDeaths counts nobody) and from the stone's call when nothing stands
	 after its audit (ForceNextWave, 2026-12-07).}
	WaveActive = False
	Debug.Trace("ZFW: wave " + Wave + " cleared, " + CorpseCount + " corpses listed")
	If LightbornKind >= 0
		LightbornCleanup()                  ; no blessing since 2026-12-08 night (curator: "remove the buffs the lightborn give you after killing them")
	EndIf
	ShowBanner(OBJ_CLEARED)
	If Wave % BOSS_EVERY == 0
		PlaceChests(CHESTS_PER_BOSS)
		Debug.Notification("The fog has left new caches in the wood.")
	EndIf
	CorpseWipeAt = Utility.GetCurrentRealTime() + CORPSE_WIPE_DELAY
	NextWaveAt = Utility.GetCurrentRealTime() + NEXT_WAVE_DELAY
EndFunction

Function ForceNextWave()
	{Nothing stands after the stone's call and its audit: the wave ends now and the next comes in FORCED_WAVE_DELAY s
	 (curator, 2026-12-07: "if non left standing forces next wave").}
	Debug.Trace("ZFW: wave " + Wave + ": nothing stands after the stone's call; the wave is forced on")
	WaveCleared()
	NextWaveAt = Utility.GetCurrentRealTime() + FORCED_WAVE_DELAY
	Debug.Notification("Nothing stands in the fog. The next wave comes.")
EndFunction

Int Function AuditSpawns(String asWhy, ObjectReference akStone)
	{Every spawn still on the books, looked at one by one (curator, 2026-12-07: "waves are getting stuck again even after
	 calling enemies to the stone, make sure the stone checks for left over enemies"): the dead are left to ProcessDeaths;
	 a deleted one is gone from the world and leaves the books; a disabled one is enabled; one at 0 Health that will not
	 die is killed; with a stone, one that did not arrive on its ring is moved there again, and one that has no 3D beside
	 the stone a second after that is gone from the world too (Doom, off the books). Returns how many stand; every one
	 taken off is traced with what it was.}
	Int standing = 0
	Int i = 0
	While i < Spawned.Length
		Actor a = Spawned[i]
		If a != None && !a.IsDead() && !IsHung(a)
			TickRef = a
			String why = ""
			If a.IsDeleted()
				why = "deleted"
			ElseIf a.GetActorValue("Health") <= 0.0
				why = "at 0 Health and not dead: killed"
				a.KillEssential(PlayerRef)
			Else
				If a.IsDisabled()
					a.Enable()
					Debug.Trace("ZFW " + asWhy + ": " + a.GetDisplayName() + " (" + a + ") was disabled: enabled")
				EndIf
				If akStone != None && (a.GetDistance(akStone) > GATHER_RING_OUTER + 300.0 || !a.Is3DLoaded())
					Debug.Trace("ZFW " + asWhy + ": " + a.GetDisplayName() + " (" + a + ") is " + (a.GetDistance(akStone) as Int) + " from the stone with 3D " + a.Is3DLoaded() + ": moved to the ring again")
					a.MoveTo(akStone, GATHER_RING, 0.0, GATHER_DROP, False)
					Utility.Wait(1.0)
					a.StopCombat()
					a.StartCombat(PlayerRef)
					If !a.Is3DLoaded()
						why = "no 3D beside the stone"
					EndIf
				EndIf
			EndIf
			If why != ""
				Debug.Trace("ZFW " + asWhy + ": " + a.GetDisplayName() + " (" + a + ") " + why + "; off the books (distance " + (a.GetDistance(PlayerRef) as Int) + ", disabled " + a.IsDisabled() + ", health " + (a.GetActorValue("Health") as Int) + ", z " + (a.GetPositionZ() as Int) + ")")
				If why == "no 3D beside the stone"
					Doom(a)
				EndIf
				If why != "at 0 Health and not dead: killed"
					ClearSlot(i)
					Spawned[i] = None
				EndIf
			Else
				standing += 1
			EndIf
		EndIf
		i += 1
	EndWhile
	Return standing
EndFunction

Int Function CountAlive()
	Int n = 0
	Int i = 0
	While i < Spawned.Length
		If Spawned[i] != None
			n += 1
		EndIf
		i += 1
	EndWhile
	Return n
EndFunction

Function TraceSpawns(String asWhy)
	{Every spawn still in the array, with what decides whether it can die: outside the trace budget, at most
	 a few times per wave (the stall log and the stone's gather). The 2026-11-14 stalls left no trace at all.}
	Int i = 0
	While i < Spawned.Length
		Actor a = Spawned[i]
		If a != None
			Debug.Trace("ZFW " + asWhy + ": " + a.GetDisplayName() + " (" + a + ") base " + a.GetBaseObject() + "; dead " + a.IsDead() + ", health " + a.GetActorValue("Health") + ", bleedout " + a.IsBleedingOut() + ", 3D " + a.Is3DLoaded() + ", disabled " + a.IsDisabled() + ", distance " + a.GetDistance(PlayerRef) + ", z " + a.GetPositionZ() + " (player " + PlayerRef.GetPositionZ() + "), LOS " + a.HasLOS(PlayerRef) + ", combat " + a.GetCombatState() + ", target " + a.GetCombatTarget() + ", AI " + a.IsAIEnabled() + ", in wood " + (a.GetWorldSpace() == FogWoodWorld))
		EndIf
		i += 1
	EndWhile
EndFunction

Function GatherToStone(ObjectReference akStone)
	{The stone's "Call them to the stone" (curator, 2026-11-20; from 2026-11-15 to then it wiped the wave and spawned
	 the next). Only a flag and the stone: the loop acts on them in its own tick, so this never runs beside SpawnWave
	 or ProcessDeaths (the InTick rule). Between waves the call brings the next wave at once instead.}
	If !Running
		Return
	EndIf
	GatherStone = akStone
	GatherAsked = True
	Debug.Notification("The fog stirs.")
EndFunction

Function GatherAll(ObjectReference akStone)
	{Every living spawn, then every living Lightborn minion, set on the ring round the stone (GATHER_RING) and
	 restarted on the player. The wave goes on: nothing is killed, no cache is skipped. Logged like a stall. Since
	 2026-12-07 the call then waits GATHER_SETTLE s and audits the books (AuditSpawns: whatever is not standing beside
	 the stone leaves them), and with nothing standing the wave is forced on (ForceNextWave): "waves are getting stuck
	 again even after calling enemies to the stone".}
	Int n = 0
	Int i = 0
	While i < Spawned.Length
		Actor a = Spawned[i]
		If a != None && !a.IsDead()
			n += 1
		EndIf
		i += 1
	EndWhile
	Int minions = 0
	Int minions2 = 0
	If LightbornRef != None
		minions = (LightbornRef as ZFW_LightbornScript).LivingMinions()
	EndIf
	If LightbornRef2 != None
		minions2 = (LightbornRef2 as ZFW_LightbornScript).LivingMinions()
	EndIf
	minions += minions2                         ; a pair's (2026-12-08 night): both gods' minions share the ring
	Debug.Trace("ZFW: wave " + Wave + ": the stone gathers " + n + " spawns and " + minions + " Lightborn minions to it")
	TraceSpawns("gathered")
	Int k = 0
	i = 0
	While i < Spawned.Length
		Actor a = Spawned[i]
		If a != None && !a.IsDead() && !IsHung(a)
			GatherOne(a, akStone, k, n + minions)
			k += 1
		EndIf
		i += 1
	EndWhile
	If minions - minions2 > 0
		(LightbornRef as ZFW_LightbornScript).GatherMinions(akStone, k, n + minions)
		k += minions - minions2
	EndIf
	If minions2 > 0
		(LightbornRef2 as ZFW_LightbornScript).GatherMinions(akStone, k, n + minions)
	EndIf
	LastGatherAt = Utility.GetCurrentRealTime()
	Utility.Wait(GATHER_SETTLE)
	Int standing = AuditSpawns("after the gather", akStone)
	Debug.Trace("ZFW: wave " + Wave + ": " + standing + " of " + n + " spawns stand at the stone after the audit")
	TraceSpawns("at the stone")
	If standing == 0
		ForceNextWave()
	Else
		Debug.Notification("The fog brings " + standing + " to the stone.")
	EndIf
EndFunction

Function GatherOne(Actor akActor, ObjectReference akStone, Int aiIndex, Int aiTotal)
	{Spot aiIndex of aiTotal on the gather ring: the first GATHER_INNER spread round GATHER_RING, the rest round
	 GATHER_RING_OUTER; GATHER_DROP above the stone, so the actor lands on the ground. Called by the Lightborn script
	 for its minions too (one shared ring).}
	Float r = GATHER_RING
	Float ang
	If aiTotal <= GATHER_INNER
		ang = 360.0 * aiIndex / aiTotal
	ElseIf aiIndex < GATHER_INNER
		ang = 360.0 * aiIndex / GATHER_INNER
	Else
		r = GATHER_RING_OUTER
		ang = 360.0 * (aiIndex - GATHER_INNER) / (aiTotal - GATHER_INNER)
	EndIf
	If TraceBudget > 0
		TraceBudget -= 1
		Debug.Trace("ZFW: gathered " + akActor.GetDisplayName() + " (" + akActor + ") from " + akActor.GetDistance(akStone) + " units off the stone to the ring at " + r)
	EndIf
	TickRef = akActor
	akActor.MoveTo(akStone, r * Math.Cos(ang), r * Math.Sin(ang), GATHER_DROP, False)
	akActor.StopCombat()
	akActor.StartCombat(PlayerRef)
EndFunction

ObjectReference Function MarkerNearPlayer()
	{The cache or spawn marker nearest the player that is at least NEAR_MIN away: a clear lattice vertex at ground
	 height, so nothing lands in a tree.}
	ObjectReference best = None
	Float bestD = 1000000.0
	Int i = 0
	While i < CacheMarkers.Length
		Float d = CacheMarkers[i].GetDistance(PlayerRef)
		If d >= NEAR_MIN && d < bestD
			best = CacheMarkers[i]
			bestD = d
		EndIf
		i += 1
	EndWhile
	i = 0
	While i < SpawnMarkers.Length
		Float d = SpawnMarkers[i].GetDistance(PlayerRef)
		If d >= NEAR_MIN && d < bestD
			best = SpawnMarkers[i]
			bestD = d
		EndIf
		i += 1
	EndWhile
	If best == None
		best = SpawnMarkers[Utility.RandomInt(0, SpawnMarkers.Length - 1)]
	EndIf
	Return best
EndFunction

Function Relocate(Actor akActor)
	{Moves a lost or stuck spawn to the clear marker nearest the player and restarts it on them.}
	ObjectReference marker = MarkerNearPlayer()
	If TraceBudget > 0
		TraceBudget -= 1
		Debug.Trace("ZFW: brought " + akActor.GetDisplayName() + " (" + akActor + ") from " + akActor.GetDistance(PlayerRef) + " units to " + marker.GetDistance(PlayerRef) + " units off the player")
	EndIf
	akActor.MoveTo(marker)
	akActor.StopCombat()
	akActor.StartCombat(PlayerRef)
EndFunction

Function Refocus(Actor akActor)
	{Every second: a spawn that is not in combat, is searching, or fights anything but the player is restarted
	 on the player (curator: "always chasing the player"). StartCombat hands the actor the player's current
	 position, so the fog never loses them. A spawn found on another target is logged (Papyrus log, budgeted).}
	Actor target = akActor.GetCombatTarget()
	If akActor.GetCombatState() != 1 || target != PlayerRef
		If target != None && target != PlayerRef && TraceBudget > 0
			TraceBudget -= 1
			Debug.Trace("ZFW target: " + akActor.GetDisplayName() + " (" + akActor + ") targets " + target.GetDisplayName() + " (" + target + "): hostile " + akActor.IsHostileToActor(target) + "/" + target.IsHostileToActor(akActor) + ", arena faction " + akActor.IsInFaction(ArenaFaction) + "/" + target.IsInFaction(ArenaFaction) + ", relationship " + akActor.GetRelationshipRank(target))
		EndIf
		If akActor.GetCombatState() != 0
			akActor.StopCombat()
		EndIf
		akActor.StartCombat(PlayerRef)
	EndIf
EndFunction

Function SpawnHit(Actor akVictim, Actor akAggressor, Form akSource, Projectile akProjectile)
	{From ZFW_SpawnAlias: a spawn was hit by something that is not the player. Logged with the facts that decide
	 whether the engine should have treated it as a friendly hit.}
	If TraceBudget <= 0
		Return
	EndIf
	TraceBudget -= 1
	Debug.Trace("ZFW hit: " + akAggressor.GetDisplayName() + " (" + akAggressor + ") hit " + akVictim.GetDisplayName() + " (" + akVictim + ") with " + akSource + " projectile " + akProjectile + "; aggressor in arena faction " + akAggressor.IsInFaction(ArenaFaction) + ", aggressor target " + akAggressor.GetCombatTarget() + ", victim hostile to aggressor " + akVictim.IsHostileToActor(akAggressor) + ", victim combat state " + akVictim.GetCombatState())
EndFunction

FormList Function TierFor(Int aiWave)
	If aiWave <= 3
		Return Tier1
	ElseIf aiWave <= 6
		Return Tier2
	ElseIf aiWave <= 9
		Return Tier3
	ElseIf aiWave <= 12
		Return Tier4
	EndIf
	Return Tier5
EndFunction

Int[] Function ShuffledMarkers()
	Int n = SpawnMarkers.Length
	Int[] order = new Int[12]
	Int i = 0
	While i < n
		order[i] = i
		i += 1
	EndWhile
	i = n - 1
	While i > 0
		Int j = Utility.RandomInt(0, i)
		Int t = order[i]
		order[i] = order[j]
		order[j] = t
		i -= 1
	EndWhile
	Return order
EndFunction

Function ClearSlot(Int aiIndex)
	ReferenceAlias slot = GetAlias(aiIndex + 1) as ReferenceAlias
	If slot != None
		slot.Clear()
	EndIf
EndFunction

Function ClearSpawns()
	LightbornCleanup()
	Int i = 0
	While i < Spawned.Length
		Actor a = Spawned[i]
		If a != None
			ClearSlot(i)
			Doom(a)
			Spawned[i] = None
		EndIf
		i += 1
	EndWhile
EndFunction

Function ClearCorpses(Bool abNow = False)
	{The listed corpses go to the wipe worker (OnWipe), which disables them, deletes them a second later, sweeps every
	 other dead arena actor in the wood and, when asked, the drops and the ground; the tick never waits on a Disable or
	 Delete (2026-12-07: a latent call in this wipe that never returned hung the tick for good - wave cleared, no next
	 wave; two player reports, spiders and Vatyrs). abNow (EndRun): here and now, as before.}
	If abNow
		Int j = 0
		While j < CorpseCount
			If Corpses[j] != None
				Doom(Corpses[j])
				Corpses[j] = None
			EndIf
			j += 1
		EndWhile
		CorpseCount = 0
		SweepCorpses()
		Return
	EndIf
	If Wiping
		Return                                  ; the worker is still on the last batch: these wait a tick
	EndIf
	If !ToWipe
		ToWipe = new Actor[80]
	EndIf
	Int listed = 0
	Int i = 0
	While i < CorpseCount
		If Corpses[i] != None && ToWipeCount < ToWipe.Length
			ToWipe[ToWipeCount] = Corpses[i]
			ToWipeCount += 1
			listed += 1
		EndIf
		Corpses[i] = None
		i += 1
	EndWhile
	CorpseCount = 0
	StartWipe(listed)
EndFunction

Function StartWipe(Int aiListed)
	{Starts the wipe worker when there is anything for it: handed corpses, the doomed queue, or the drop/ground asks.}
	If Wiping
		Return
	EndIf
	If ToWipeCount == 0 && DoomedCount == 0 && DoomedRefCount == 0 && !DropsAsked && !GroundAsked
		Return
	EndIf
	Wiping = True
	WipeStarted = Utility.GetCurrentRealTime()
	WipeStep = "start"
	WipeRef = None
	If aiListed > 0 || DropsAsked || GroundAsked
		Debug.Trace("ZFW: wipe asked: " + aiListed + " listed corpses, " + DoomedCount + " doomed, drops " + DropsAsked + ", ground " + GroundAsked)
	EndIf
	RegisterForModEvent("ZFW_Wipe", "OnWipe")
	SendModEvent("ZFW_Wipe")
EndFunction

Event OnWipe(String asEventName, String asStringArg, Float afNumArg, Form akSender)
	{The wipe worker, on its own thread (StartWipe). Every ref it acts on is in WipeRef, so an abandoned worker's
	 culprit is known (Tick) and skipped from then on.}
	Int disabled = 0
	Int i = 0
	WipeStep = "disable"
	While i < ToWipeCount
		Actor a = ToWipe[i]
		If a != None
			WipeRef = a
			If !IsHung(a)
				Doom(a)
				disabled += 1
			EndIf
		EndIf
		ToWipe[i] = None
		i += 1
	EndWhile
	ToWipeCount = 0
	Utility.Wait(1.0)                           ; Disable() and Delete() a second apart (Doom's rule)
	WipeStep = "delete"
	Int deleted = DoomedCount + DoomedRefCount
	DeleteDoomed()
	WipeStep = "sweep corpses"
	WipeRef = None
	Int swept = SweepCorpses()
	If DropsAsked
		DropsAsked = False
		WipeStep = "drops"
		ClearDrops()
	EndIf
	If GroundAsked
		GroundAsked = False
		WipeStep = "ground"
		SweepGround()
	EndIf
	WipeStep = "done"
	WipeRef = None
	If disabled > 0 || deleted > 0 || swept > 0
		Debug.Trace("ZFW: wipe done: " + disabled + " corpses disabled, " + deleted + " deleted, " + swept + " swept, in " + ((Utility.GetCurrentRealTime() - WipeStarted) as Int) + " s")
	EndIf
	Wiping = False
EndEvent

Function RememberHung(String asStep, ObjectReference akRef)
	{A step (and the ref it was on) that hung a tick or the wipe worker: the last 8 are kept for the run.}
	If !HungRefs
		HungRefs = new ObjectReference[8]
		HungSteps = new String[8]
		HungCount = 0
	EndIf
	Int slot = HungCount % 8
	HungRefs[slot] = akRef
	HungSteps[slot] = asStep
	HungCount += 1
EndFunction

Bool Function IsHung(ObjectReference akRef)
	{True for a ref whose latent call hung a tick or the wipe this run: nothing touches it again.}
	If !HungRefs || akRef == None
		Return False
	EndIf
	Int i = 0
	While i < HungRefs.Length
		If HungRefs[i] == akRef
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

Bool Function IsHungStep(String asStep)
	{True for a ref-less step that hung a tick this run (the lantern post): skipped for the run.}
	If !HungSteps
		Return False
	EndIf
	Int i = 0
	While i < HungSteps.Length
		If HungSteps[i] == asStep && HungRefs[i] == None
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

Int Function SweepCorpses()
	{Every dead actor of the arena faction in the wood that the corpse list did not hold. Co-op (curator, 2026-11-10):
	 when the host's script deletes a corpse, Skyrim Together relinquishes its ownership instead of removing it, the
	 server hands the dead character to another player, and sends it back to the host as a dead spawn when the host
	 re-enters the wood (89 at one run's start in tp_client.log). Spawned characters get their factions back, so the
	 faction test finds them; the player, companions, remote players and summons are not in it. Returns the count.}
	ObjectReference[] found = PO3_SKSEFunctions.FindAllReferencesOfFormType(PlayerRef, 43, SWEEP_RADIUS)    ; 43 = NPC_ bases: every actor
	If !found
		Return 0
	EndIf
	Int swept = 0
	Int i = 0
	While i < found.Length
		Actor a = found[i] as Actor
		If a != None && a != PlayerRef && !a.IsDisabled() && a.IsDead() && a.IsInFaction(ArenaFaction) && a.GetWorldSpace() == FogWoodWorld && !IsHung(a)
			WipeRef = a
			Doom(a)
			swept += 1
		EndIf
		i += 1
	EndWhile
	Return swept
EndFunction

Function Doom(Actor akBody)
	{Disables the body now and queues its Delete() for a later tick (DeleteDoomed). Disable() + Delete() in one frame
	 freed a corpse's 3D root under a queued weapon re-hang job (SkyrimSE.exe+0FDDB2D, a player's crash in the arena
	 on 2026-11-07); whether a second's gap is enough is unverified. A full queue deletes at once, as before.}
	akBody.Disable()
	If !Doomed
		Doomed = new Actor[120]
	EndIf
	If DoomedCount < Doomed.Length
		Doomed[DoomedCount] = akBody
		DoomedCount += 1
	Else
		akBody.Delete()
	EndIf
EndFunction

Function DoomRef(ObjectReference akRef, Bool abFade)
	{Disables a placed FX reference now (fading if asked) and queues its Delete() for a later tick (DeleteDoomed), the
	 Doom() rule: the manifest beam, light and mist swirls were Disable(True)d and Delete()d in one call until the
	 2026-11-20 19:06 crash at Tyr's landing (the render thread on a particle system; cause open, see FogWood.md).}
	If akRef == None
		Return
	EndIf
	akRef.Disable(abFade)
	If !DoomedRefs
		DoomedRefs = new ObjectReference[16]
	EndIf
	If DoomedRefCount < DoomedRefs.Length
		DoomedRefs[DoomedRefCount] = akRef
		DoomedRefCount += 1
	Else
		akRef.Delete()
	EndIf
EndFunction

Function DeleteDoomed()
	{Deletes the bodies Doom() and the FX DoomRef() disabled on an earlier tick.}
	Int i = 0
	If Doomed
		While i < DoomedCount
			If Doomed[i] != None
				WipeRef = Doomed[i]
				If !IsHung(Doomed[i])
					Doomed[i].Delete()
				EndIf
				Doomed[i] = None
			EndIf
			i += 1
		EndWhile
		DoomedCount = 0
	EndIf
	If DoomedRefs
		i = 0
		While i < DoomedRefCount
			If DoomedRefs[i] != None
				WipeRef = DoomedRefs[i]
				If !IsHung(DoomedRefs[i])
					DoomedRefs[i].Delete()
				EndIf
				DoomedRefs[i] = None
			EndIf
			i += 1
		EndWhile
		DoomedRefCount = 0
	EndIf
EndFunction

Function RotateDrops()
	{At each new wave: what was dropped two waves ago and never picked up is swept; last wave's drops get one
	 more wave on the ground.}
	Int i = 0
	While i < OldDropCount
		If OldDrops[i] != None
			WipeRef = OldDrops[i]
			If !IsHung(OldDrops[i])
				OldDrops[i].Disable()
				OldDrops[i].Delete()
			EndIf
			OldDrops[i] = None
		EndIf
		i += 1
	EndWhile
	ObjectReference[] swap = OldDrops
	OldDrops = Drops
	OldDropCount = DropCount
	Drops = swap
	DropCount = 0
EndFunction

Function ClearDrops()
	{Both generations go: at every new wave (since 2026-11-09, the curator: the ground is cleaned each wave; before,
	 a drop survived one wave) and at the run's end.}
	RotateDrops()
	RotateDrops()
EndFunction

Function SweepGround()
	{Every loose weapon, armour piece, ammo stack and potion lying in the wood goes: what the dead dropped from their
	 hands (the engine's own drop, never in Drops), severed limbs' gear, and what the player set down (the entry
	 message says so). Containers, the stones and the markers are other form types and stay.}
	SweepType(41)                               ; WEAP
	SweepType(26)                               ; ARMO
	SweepType(42)                               ; AMMO
	SweepType(46)                               ; ALCH
EndFunction

Function SweepType(Int aiFormType)
	ObjectReference[] found = PO3_SKSEFunctions.FindAllReferencesOfFormType(PlayerRef, aiFormType, SWEEP_RADIUS)
	If !found
		Return
	EndIf
	Int swept = 0
	Int i = 0
	While i < found.Length
		ObjectReference r = found[i]
		If r != None && !r.IsDisabled() && r.GetWorldSpace() == FogWoodWorld && !IsHung(r)
			WipeRef = r
			r.Disable()
			r.Delete()
			swept += 1
		EndIf
		i += 1
	EndWhile
	If swept > 0 && TraceBudget > 0
		TraceBudget -= 1
		Debug.Trace("ZFW: swept " + swept + " loose refs of form type " + aiFormType)
	EndIf
EndFunction

; ======================= The second layer (2026-11-20): darkness, lanterns, the Lightborn =======================

Int Function LightbornWave(Int aiWave)
	{The kind of Lightborn a wave brings: every LIGHTBORN_EVERY-th wave, the seven in order (0-6), then PAIRS (2026-12-08
	 night, curator: "after killing all the lightborn, have them spawn in pairs every 5 waves", "2 different lightborn not
	 2 of the same"): this is the first of the pair, LightbornPairWave the second; pair p = aiWave / 5 - 8 brings kinds
	 2p and 2p + 1 modulo 7 (wave 40 Tyr + Esara, 45 Morala + Irlanda, 50 Saldrin + Erodan, 55 Malphas + Tyr, 60 Esara +
	 Morala...: every god returns in turn, never beside itself). -1 for a horde wave. No theme boss wave past 35.}
	If Lightborn == None || (aiWave % LIGHTBORN_EVERY) != 0
		Return -1
	EndIf
	Int n = Lightborn.GetSize()
	Int lb = aiWave / LIGHTBORN_EVERY - 1
	If lb < n
		Return lb
	EndIf
	If n < 2
		Return -1
	EndIf
	Return (2 * (lb - n)) % n
EndFunction

Int Function LightbornPairWave(Int aiWave)
	{The second god of a pair wave (see LightbornWave), -1 before the seventh and on horde waves.}
	If Lightborn == None || (aiWave % LIGHTBORN_EVERY) != 0
		Return -1
	EndIf
	Int n = Lightborn.GetSize()
	Int lb = aiWave / LIGHTBORN_EVERY - 1
	If lb < n || n < 2
		Return -1
	EndIf
	Return (2 * (lb - n) + 1) % n
EndFunction

Function ApplyDarkness(Int aiWave)
	{One tier darker a wave: Darkness[0] is the wood's own weather, then ZFW_Dark01-10 (tools/07). The first is forced
	 at once (the run starts in it), the rest fade in over the weather's transition. A Lightborn wave is tier 0, the
	 wood's own light (curator, 2026-11-29, recording 16:15: "all the light goes away once the lightborn spawn in, lets
	 keep the woods lit up when fighting Lightborn" - wave 5 landed in the manifest murk, tier 7's colours in heavy fog,
	 which RestoreDarkness then left to fade at the weather's own pace, so the whole fight was dark); the next wave's
	 tier fades in after the god.}
	If Darkness == None || Darkness.GetSize() == 0
		Return
	EndIf
	Int tier = aiWave - 1
	If tier < 0 || LightbornWave(aiWave) >= 0
		tier = 0
	EndIf
	If tier > Darkness.GetSize() - 1
		tier = Darkness.GetSize() - 1
	EndIf
	If tier == DarkTier
		Return
	EndIf
	Weather w = Darkness.GetAt(tier) as Weather
	If w == None
		Return
	EndIf
	If DarkTier < 0
		w.ForceActive(True)
	Else
		w.SetActive(True, False)
	EndIf
	DarkTier = tier
EndFunction

Function ReleaseDarkness()
	If DarkTier >= 0
		Weather.ReleaseOverride()
		DarkTier = -1
	EndIf
EndFunction

Bool Function IsLanternMarker(Int aiPick)
	If !LanternMarkers
		Return False
	EndIf
	Return LanternMarkers[0] == aiPick || LanternMarkers[1] == aiPick || LanternMarkers[2] == aiPick
EndFunction

Function PlaceLanterns()
	{One lantern post a wave, further out into the wood each time (curator, 2026-11-28: "don't spawn lantern posts next
	 to each other, 1 should spawn per wave spanning further out"): LANTERN_FIRST + LANTERN_STEP * wave from the entry
	 (LANTERN_MAX at most), on a golden-angle spiral (wave * 137.5 degrees, no two neighbours in one direction), the angle
	 stepping on until the spot is LANTERN_APART from every standing post, snapped to the centre of its 256-unit lattice
	 cell (tools/01: the entry at the origin, trunks on the vertices, so a centre is 128 clear of every tree) and set on
	 the ground by Prophecy's ZP_Aim.GroundBelow ray from a placed XMarkerHeading (no collision of its own; the entry's
	 height when the ray finds nothing). Posts stay lit until the run ends; past 40 the oldest goes out.}
	If LanternPost == None
		Return
	EndIf
	If !LanternPosts
		LanternPosts = new ObjectReference[40]
		LanternPartRefs = new ObjectReference[80]
		LanternCount = 0
	EndIf
	If !LanternMarkers
		LanternMarkers = new Int[3]
		LanternMarkers[0] = -1                  ; kept for the cache placement's IsLanternMarker; no post stands on a marker now
		LanternMarkers[1] = -1
		LanternMarkers[2] = -1
	EndIf
	Float cx0 = 0.0
	Float cy0 = 0.0
	Float cz0 = 72.0
	If EntryMarker != None
		cx0 = EntryMarker.GetPositionX()
		cy0 = EntryMarker.GetPositionY()
		cz0 = EntryMarker.GetPositionZ()
	EndIf
	Float dist = LANTERN_FIRST + LANTERN_STEP * Wave
	If dist > LANTERN_MAX
		dist = LANTERN_MAX
	EndIf
	Float ang = Wave * 137.5
	Float cx = CellCentre(cx0 + dist * Math.Sin(ang))
	Float cy = CellCentre(cy0 + dist * Math.Cos(ang))
	Int tries = 0
	While !FarFromPosts(cx, cy) && tries < 8
		ang += 47.0
		cx = CellCentre(cx0 + dist * Math.Sin(ang))
		cy = CellCentre(cy0 + dist * Math.Cos(ang))
		tries += 1
	EndWhile
	Float gz = cz0
	Form probeBase = Game.GetFormFromFile(0x000034, "Skyrim.esm")   ; XMarkerHeading
	If probeBase != None
		ObjectReference probe = PlayerRef.PlaceAtMe(probeBase, 1, False, True)
		If probe != None
			probe.SetPosition(cx, cy, cz0 + 300.0)
			Float[] ground = ZP_Aim.GroundBelow(probe, 50.0, 1200.0)
			If ground && ground.Length >= 1
				gz = ground[0]
			EndIf
			probe.Delete()
		EndIf
	EndIf
	Int slot = LanternCount % 40
	DoomRef(LanternPosts[slot], False)           ; the 41st post takes the first one's slot
	DoomRef(LanternPartRefs[slot * 2], False)
	DoomRef(LanternPartRefs[slot * 2 + 1], False)
	LanternPosts[slot] = None
	LanternPartRefs[slot * 2] = None
	LanternPartRefs[slot * 2 + 1] = None
	ObjectReference l = PlayerRef.PlaceAtMe(LanternPost, 1, False, True)
	If l != None
		Float yaw = Utility.RandomFloat(0.0, 360.0)
		l.SetPosition(cx, cy, gz)
		l.SetAngle(0.0, 0.0, yaw)
		l.Enable()
		LanternPosts[slot] = l
		HangLantern(l, yaw, slot)
		LanternCount += 1
	EndIf
	Debug.Trace("ZFW: wave " + Wave + ": lantern post " + LanternCount + " at " + (cx as Int) + ", " + (cy as Int) + ", " + (gz as Int) + " (" + (dist as Int) + " from the entry, " + tries + " angle steps)")
EndFunction

Bool Function FarFromPosts(Float afX, Float afY)
	{True when no standing lantern post is within LANTERN_APART of the spot (flat distance).}
	If !LanternPosts
		Return True
	EndIf
	Int i = 0
	While i < LanternPosts.Length
		ObjectReference p = LanternPosts[i]
		If p != None
			Float dx = p.GetPositionX() - afX
			Float dy = p.GetPositionY() - afY
			If dx * dx + dy * dy < LANTERN_APART * LANTERN_APART
				Return False
			EndIf
		EndIf
		i += 1
	EndWhile
	Return True
EndFunction

Float Function CellCentre(Float afCoord)
	{The centre of the 256-unit lattice cell holding afCoord; the lattice's origin is the entry at 0, 0.}
	Return (Math.Floor(afCoord / 256.0) + 0.5) * 256.0
EndFunction

Function HangLantern(ObjectReference akPost, Float afYaw, Int aiSlot)
	{The post mesh (Riften's RTLampPost01) is a bare pole with a hook; the curator saw "no lanterns connected to them"
	 (2026-11-20). Enderal's own Riverville cells hang STAT Lantern 09151C at local (0, -95, 189) and the candle flame
	 MSTT TESTCandleFlame01 0B9FAD at (0, -93, 191) under that hook (33 posts measured, clockwise yaw), so each post
	 gets the same two, turned with it. Forms by FormID from Skyrim.esm, nothing new mastered.}
	If !LanternPartRefs
		LanternPartRefs = new ObjectReference[80]
	EndIf
	Form lantern = Game.GetFormFromFile(0x09151C, "Skyrim.esm")
	Form flame = Game.GetFormFromFile(0x0B9FAD, "Skyrim.esm")
	Float sinY = Math.Sin(afYaw)
	Float cosY = Math.Cos(afYaw)
	Float x = akPost.GetPositionX()
	Float y = akPost.GetPositionY()
	Float z = akPost.GetPositionZ()
	If lantern != None
		ObjectReference r = akPost.PlaceAtMe(lantern, 1, False, True)
		If r != None
			r.SetPosition(x + (-95.0) * sinY, y + (-95.0) * cosY, z + 189.0)   ; local (0, -95): x += ly sin, y += ly cos
			r.SetAngle(0.0, 0.0, afYaw)
			r.Enable()
			LanternPartRefs[aiSlot * 2] = r
		EndIf
	EndIf
	If flame != None
		ObjectReference f = akPost.PlaceAtMe(flame, 1, False, True)
		If f != None
			f.SetPosition(x + (-93.0) * sinY, y + (-93.0) * cosY, z + 191.0)
			f.SetAngle(0.0, 0.0, afYaw)
			f.Enable()
			LanternPartRefs[aiSlot * 2 + 1] = f
		EndIf
	EndIf
EndFunction

Function PlaceStoneBeacon()
	{The beacon on the exit stone, if it is not standing: the manifest beam at BEACON_SCALE with its top BEACON_SCALE x
	 MANIFEST_BEAM_LENGTH above the stone (its strips run down onto the ground), and the beacon light 300 above it.}
	If WoodStone == None
		Return
	EndIf
	Bool beamUp = StoneBeaconRef != None && !StoneBeaconRef.IsDisabled() && !StoneBeaconRef.IsDeleted()
	Bool lightUp = StoneBeaconLightRef != None && !StoneBeaconLightRef.IsDisabled() && !StoneBeaconLightRef.IsDeleted()
	If beamUp && lightUp
		Return
	EndIf
	Float x = WoodStone.GetPositionX()
	Float y = WoodStone.GetPositionY()
	Float z = WoodStone.GetPositionZ()
	If !beamUp
		Activator beam = Game.GetFormFromFile(ID_MANIFEST_BEAM, PLUGIN_FILE) as Activator
		If beam != None
			StoneBeaconRef = WoodStone.PlaceAtMe(beam, 1, False, True)
			If StoneBeaconRef != None
				StoneBeaconRef.SetAngle(0.0, 0.0, 0.0)
				StoneBeaconRef.SetScale(BEACON_SCALE)
				StoneBeaconRef.SetPosition(x, y, z + MANIFEST_BEAM_LENGTH * BEACON_SCALE)
				StoneBeaconRef.Enable(True)
			EndIf
		EndIf
	EndIf
	If !lightUp
		Light l = Game.GetFormFromFile(ID_STONE_BEACON_LIGHT, PLUGIN_FILE) as Light
		If l != None
			StoneBeaconLightRef = WoodStone.PlaceAtMe(l, 1, False, True)
			If StoneBeaconLightRef != None
				StoneBeaconLightRef.SetPosition(x, y, z + 300.0)
				StoneBeaconLightRef.Enable()
			EndIf
		EndIf
	EndIf
	Debug.Trace("ZFW: the stone's beacon stands at (" + (x as Int) + ", " + (y as Int) + ", " + (z as Int) + "): beam " + StoneBeaconRef + ", light " + StoneBeaconLightRef)
EndFunction

Function ClearStoneBeacon()
	{The beacon fades and goes (DoomRef) at the run's end.}
	DoomRef(StoneBeaconRef, True)
	StoneBeaconRef = None
	DoomRef(StoneBeaconLightRef, True)
	StoneBeaconLightRef = None
EndFunction

Function ClearLanterns()
	{Every post, lantern and flame of the run goes out now and is deleted on a later tick (DoomRef: the flame is a
	 particle effect); the run's end calls it. Lanterns / LanternParts are the 2026-11-20 arrays of older saves.}
	Int i = 0
	If LanternPosts
		While i < LanternPosts.Length
			DoomRef(LanternPosts[i], False)
			LanternPosts[i] = None
			i += 1
		EndWhile
	EndIf
	If LanternPartRefs
		i = 0
		While i < LanternPartRefs.Length
			DoomRef(LanternPartRefs[i], False)
			LanternPartRefs[i] = None
			i += 1
		EndWhile
	EndIf
	LanternCount = 0
	i = 0
	If Lanterns
		While i < Lanterns.Length
			DoomRef(Lanterns[i], False)
			Lanterns[i] = None
			i += 1
		EndWhile
	EndIf
	If LanternParts
		i = 0
		While i < LanternParts.Length
			DoomRef(LanternParts[i], False)
			LanternParts[i] = None
			i += 1
		EndWhile
	EndIf
EndFunction

Function SpawnLightborn(Int aiKind, Bool abSecond = False)
	{Every LIGHTBORN_EVERY-th wave up to the seventh: the fog takes a dead god's shape - one actor in slot 1, no horde.
	 Past the seventh (2026-12-08 night, curator: "after killing all the lightborn, have them spawn in pairs every 5 waves",
	 "2 different lightborn not 2 of the same") SpawnWave calls this twice, the second time with abSecond: that god takes
	 Spawned[1], LightbornRef2 / LightbornKind2, no alias and no theme of its own (the first's plays on), and emerges after
	 the first has landed (the emergence is one blocking sequence; two at once would need a worker thread).
	 The emergence (curator, 2026-11-20: "emerge from the darkness with flourishes of light and heavy fog", levitating):
	 the banner names the god; the fog closes (ManifestBegin: the ZFW_LB_Manifest weather, a rumble, four mist swirls,
	 the god's own light and Kittytail's Absolution beam over a clear vertex in front of the player, ManifestSpot); a
	 light bursts in it; the shape rises up out of the ground inside the beam, half-seen, the way Nocturnal rises from
	 her pool (the idles Enderal's Father fight sends: IdleNocturnalEnter + IdleNocturnal_Rise, with the origin on the
	 vertex so the clip's pool is the earth; curator 2026-11-28), hovers, settles its feet onto the ground and lands in
	 a burst and a dark puff (standing pose forced; the exit clip would sink it into the terrain), and only then fights.
	 Restrained until it lands, so its AI cannot cut the idle. Knockdown-immune from the placing (LightbornRace). The beam and light go as it lands, the mist stays with the fight, the wood's own light returns at once
	 (RestoreDarkness, accelerated: a Lightborn wave is lit, LightbornWave; curator 2026-11-29). A run ending mid-emergence deletes the shape (ManifestAborted). Gear and spells by plugin +
	 FormID (LightbornGear, generated); the kind's own script runs its fight (ZFW_LightbornScript.Begin); its death
	 grants the kind's blessing (Tick).}
	ActorBase base = Lightborn.GetAt(aiKind) as ActorBase
	ObjectReference spot = ManifestSpot()
	Actor a = spot.PlaceAtMe(base, 1, False, True) as Actor
	If a == None
		Debug.Trace("ZFW: Lightborn " + aiKind + " could not be placed")
		Return
	EndIf
	Race immune = LightbornRace(aiKind)
	If immune != None && a.GetRace() != immune
		a.SetRace(immune)                       ; knockdown immunity (curator 2026-11-28): the copy of its face's race with NoKnockdowns;
	EndIf                                       ; the Traits template hands the original on at load, so the placed actor is moved onto the copy
	Prepare(a, False, False)
	a.SetActorValue("AttackDamageMult", LB_DAMAGE_MULT)
	Float swing = LB_WEAPON_SPEED
	If aiKind == 5
		swing = LB_WEAPON_SPEED * ERODAN_SPEED_MULT     ; Erodan swings twice as fast (2026-12-08 night)
	EndIf
	a.SetActorValue("WeaponSpeedMult", swing)
	a.SetActorValue("LeftWeaponSpeedMult", swing)
	LightbornGear(aiKind, a)
	If !abSecond
		ReferenceAlias slot = GetAlias(1) as ReferenceAlias
		If slot != None
			slot.ForceRefTo(a)
		EndIf
	EndIf
	ShowBanner(OBJ_LB0 + aiKind)
	Manifesting = True                          ; Tick() leaves the waves alone until the landing (or MANIFEST_TIMEOUT)
	ManifestStarted = Utility.GetCurrentRealTime()
	Debug.Trace("ZFW: wave " + Wave + ": Lightborn " + aiKind + " (" + a.GetDisplayName() + ") manifests " + (spot.GetDistance(PlayerRef) as Int) + " units from the player")
	If !abSecond
		BossMusic(True, aiKind)                 ; the god's own theme cuts in as the fog closes, 9 s before it lands (a pair keeps the first's)
	EndIf
	ManifestBegin(aiKind, spot)
	Utility.Wait(1.5)
	If ManifestAborted(a)
		Return
	EndIf
	spot.PlaceAtMe(ManifestBurst)
	Utility.Wait(1.5)
	If ManifestAborted(a)
		Return
	EndIf
	a.MoveTo(spot)                              ; the origin on the vertex, at ground height: the Enter clip starts the body below it
	a.SetRestrained(True)
	a.SetAlpha(0.0, False)                      ; unseen until the Enter clip has the body under the ground (2026-11-29: the clip's
	a.Enable(False)                             ; rise is its first second, and it had passed inside Enable's fade-in, so the player
	a.SetAlpha(0.0, False)                      ; first saw a figure standing at ground height); no fade
	Int tries = 0
	While !a.Is3DLoaded() && tries < 30 && !ManifestAborted(a)
		Utility.Wait(0.1)
		tries += 1
	EndWhile
	If !Running
		Return
	EndIf
	a.SetScale(1.06)
	a.IgnoreFriendlyHits()
	a.RestoreActorValue("Health", 100000.0)
	SyncHands(a, a.GetDisplayName())            ; the graph's hand types from the weapons, now that there is a graph (2026-11-29)
	Float face = a.GetAngleZ() + a.GetHeadingAngle(PlayerRef)
	a.MoveTo(spot)                              ; set down again (the set-up above took seconds under load: wave 10's shape had
	a.SetAngle(0.0, 0.0, face)                  ; drifted) and turned to the player: it rises facing them
	Debug.SendAnimationEvent(a, "IdleNocturnalEnter")
	Debug.SendAnimationEvent(a, "IdleNocturnal_Rise")
	Float enterAt = Utility.GetCurrentRealTime()
	a.SetAlpha(MANIFEST_ALPHA, False)           ; seen from the clip's first frame, the body already under the ground
	ManifestShader.Play(a, MANIFEST_ENTER_CLIP + MANIFEST_SETTLE + 3.0)
	String curve = ""
	Int sample = 0
	While sample < 10 && !ManifestAborted(a)    ; the rise, read every 0.25 s for the log (the clip's own curve; the first was -152 at 0.5 s)
		Utility.Wait(0.25)
		curve += " " + ((LowestFootZ(a) - spot.GetPositionZ()) as Int)
		sample += 1
	EndWhile
	If !Running
		Return
	EndIf
	Debug.Trace("ZFW: the shape rises out of the ground: lowest foot over the vertex every 0.25 s from the Enter clip's start:" + curve)
	; the Enter clip must finish before the hover is measured: it is still lifting the body out of the pool until then
	While Utility.GetCurrentRealTime() < enterAt + MANIFEST_ENTER_CLIP + 0.3 && !ManifestAborted(a)
		Utility.Wait(0.1)
	EndWhile
	If !Running
		Return
	EndIf
	Float ground = spot.GetPositionZ()
	Float feet = LowestFootZ(a) - a.GetPositionZ()
	Float stand = LowestFootZ(PlayerRef) - PlayerRef.GetPositionZ()
	If stand < 0.0 || stand > 20.0
		stand = MANIFEST_FOOT_HEIGHT
	EndIf
	Float settle = feet - stand
	Debug.Trace("ZFW: the shape hovers with its feet " + feet + " above its origin (a standing foot " + stand + "); settling " + settle)
	If settle > 2.0
		a.TranslateTo(spot.GetPositionX(), spot.GetPositionY(), ground - settle, 0.0, 0.0, face, settle / MANIFEST_SETTLE, 60.0)
		Utility.Wait(MANIFEST_SETTLE + 0.2)
		a.StopTranslation()
		If ManifestAborted(a)
			Return
		EndIf
	EndIf
	; the feet touch the ground: the origin jumps back onto the spot as the pose snaps to standing, inside the burst
	a.PlaceAtMe(ManifestBurst)
	a.MoveTo(spot)
	a.SetAngle(0.0, 0.0, face)
	Debug.SendAnimationEvent(a, "IdleForceDefaultState")
	Utility.Wait(0.3)
	Debug.Trace("ZFW: the shape landed: origin z " + a.GetPositionZ() + " (ground " + ground + "), feet " + (LowestFootZ(a) - a.GetPositionZ()) + " above it")
	a.SetAlpha(1.0, True)
	a.SetRestrained(False)
	Explosion puff = Game.GetFormFromFile(ID_MANIFEST_PUFF, "Skyrim.esm") as Explosion
	If puff != None
		a.PlaceAtMe(puff)
	EndIf
	If ManifestSound != None
		ManifestSound.Play(a)
	EndIf
	ManifestEnd()
	Utility.Wait(1.0)                           ; the fade-in, the restraint's release and the bursts settle before the
	If ManifestAborted(a)                       ; combat AI swaps his gear (2026-11-20 19:06: crash in that second)
		Return
	EndIf
	a.StartCombat(PlayerRef)
	Int slotIndex = 0
	If abSecond
		slotIndex = 1
	EndIf
	Spawned[slotIndex] = a
	SpawnedElite[slotIndex] = False
	SpawnedBoss[slotIndex] = True
	LastX[slotIndex] = a.GetPositionX()
	LastY[slotIndex] = a.GetPositionY()
	StillFor[slotIndex] = 0
	FarFor[slotIndex] = 0
	If abSecond
		LightbornRef2 = a
		LightbornKind2 = aiKind
		WoundedSaid2 = False
	Else
		LightbornRef = a
		LightbornKind = aiKind
		WoundedSaid = False
	EndIf
	(a as ZFW_LightbornScript).Begin(self, aiKind)
	If aiKind == 3
		RegisterForAnimationEvent(PlayerRef, "TKDodgeForward")
		RegisterForAnimationEvent(PlayerRef, "TKDodgeBack")
		RegisterForAnimationEvent(PlayerRef, "TKDodgeLeft")
		RegisterForAnimationEvent(PlayerRef, "TKDodgeRight")
	EndIf
	WaveActive = True
	LastKillAt = Utility.GetCurrentRealTime()
	LastGatherAt = 0.0
	StallTraces = 0
	GatherAsked = False
	If abSecond
		WaveSize.SetValue(2)
	Else
		WaveSize.SetValue(1)
	EndIf
	Manifesting = False
	Debug.Trace("ZFW: wave " + Wave + ": " + a.GetDisplayName() + " has landed and fights; graph hands right " + a.GetAnimationVariableInt("iRightHandType") + " / left " + a.GetAnimationVariableInt("iLeftHandType") + " (0 = fists), weapon " + a.GetEquippedWeapon(False) + ", drawn " + a.IsWeaponDrawn())
	Utility.Wait(1.0)
	SayLine(a, 1, TopicArrive)
	If a.GetEquippedWeapon(False) != None && a.GetAnimationVariableInt("iRightHandType") == 0 && !ManifestAborted(a)
		SyncHands(a, a.GetDisplayName() + " (after the landing, right hand still fists)")   ; the backstop: sync again and redraw
		a.SheatheWeapon()
		Utility.Wait(0.6)
		If !ManifestAborted(a)
			a.DrawWeapon()
		EndIf
	EndIf
EndFunction

Function SyncHands(Actor akActor, String asWho)
	{The graph's hand types re-read from the equipped weapons, with the 3D loaded. Curator, 2026-11-29, recording 16:15:
	 "the hammer was in the hand but Tyr didn't do anything and treated the idle animation as raised unarmed fists" -
	 every idle and attack of his was a fist animation with the hammer stuck in the raised right fist. LightbornGear
	 equips the weapons while the actor is still disabled (no 3D, no graph); the engine writes iRightHandType /
	 iLeftHandType on an equip with the 3D there, and the AI's own spell-and-hammer swapping had re-equipped the hammer
	 on every earlier recording, hiding it (his AI learns no spell since the morning). Each hand's weapon, and a shield,
	 is taken off and put back once the 3D is loaded; the types before and after go to the log (warhammer = 6).}
	Int tries = 0
	While !akActor.Is3DLoaded() && tries < 20
		Utility.Wait(0.1)
		tries += 1
	EndWhile
	Weapon r = akActor.GetEquippedWeapon(False)
	Weapon l = akActor.GetEquippedWeapon(True)
	Armor s = akActor.GetEquippedShield()
	Int rBefore = akActor.GetAnimationVariableInt("iRightHandType")
	Int lBefore = akActor.GetAnimationVariableInt("iLeftHandType")
	If r != None
		akActor.UnequipItemEx(r, 1, False)
		akActor.EquipItemEx(r, 1, True, False)
	EndIf
	If l != None && l != r
		akActor.UnequipItemEx(l, 2, False)
		akActor.EquipItemEx(l, 2, True, False)
	EndIf
	If s != None
		akActor.UnequipItem(s, False, True)
		akActor.EquipItem(s, True, True)
	EndIf
	Utility.Wait(0.2)
	Debug.Trace("ZFW: " + asWho + " hands synced: right " + r + " graph type " + rBefore + " -> " + akActor.GetAnimationVariableInt("iRightHandType") + ", left " + l + " graph type " + lBefore + " -> " + akActor.GetAnimationVariableInt("iLeftHandType") + ", shield " + s + ", 3D " + akActor.Is3DLoaded() + ", drawn " + akActor.IsWeaponDrawn())
EndFunction

Race Function LightbornRace(Int aiKind)
	{The knockdown-immune race a Lightborn of this kind is placed on (curator, 2026-11-28: "make all the Lightborn knockdown
	 immune as it causes issues" - Tyr, blasted off his feet at a trunk, was rushed while ragdolled and lay 20 s at the
	 player's feet, recording 14:42): FLST ZFW_LB_Races (tools/07) = kind -> a verbatim copy of the race its face's
	 template NPC uses, with the engine's NoKnockdowns flag (atronachs, dragon priests, centurions, Enderal's Father's
	 Shadow) and ArmorRace DefaultRace so the armor still fits. By FormID, no quest property; None without the list.}
	FormList races = Game.GetFormFromFile(ID_LB_RACES, PLUGIN_FILE) as FormList
	If races == None || aiKind < 0 || aiKind >= races.GetSize()
		Return None
	EndIf
	Return races.GetAt(aiKind) as Race
EndFunction

Float Function LowestFootZ(ObjectReference akRef)
	{The lower of the two foot nodes' world Z (SKSE NetImmerse); the reference's own Z when it has neither. The Nocturnal
	 idles offset the whole skeleton from the actor's position, so this is where the body really is.}
	Float l = NetImmerse.GetNodeWorldPositionZ(akRef, "NPC L Foot [Lft ]", False)
	Float r = NetImmerse.GetNodeWorldPositionZ(akRef, "NPC R Foot [Rft ]", False)
	If l == 0.0 && r == 0.0
		Return akRef.GetPositionZ()
	ElseIf l == 0.0
		Return r
	ElseIf r == 0.0 || l < r
		Return l
	EndIf
	Return r
EndFunction

Bool Function ManifestAborted(Actor akShape)
	{The run ended (bleedout, the stone) while the shape was still manifesting: everything placed for it goes, the shape
	 too, and SpawnLightborn stops. False while the run goes on.}
	If Running
		Return False
	EndIf
	Debug.Trace("ZFW: the run ended during a Lightborn's emergence; the shape is unmade")
	BossMusic(False)
	ManifestEnd()
	ClearManifestFX()
	If akShape != None
		Manifesting = False
		akShape.Disable()
		akShape.Delete()
	EndIf
	Return True
EndFunction

ObjectReference Function ManifestSpot()
	{The clear lattice vertex a Lightborn emerges on: a cache or spawn marker between MANIFEST_MIN and MANIFEST_MAX from
	 the player, the one most in front of them (so the light is seen); none there, the nearest beyond MANIFEST_MIN.
	 A cache marker holding a Fogbound Cache is skipped (2026-12-07, curator: "all of them are rising from a chest. it
	 looks awful": by wave 35 some 27 of the 40 markers carry one, and the pick had not looked).}
	Float fx = Math.Sin(PlayerRef.GetAngleZ())
	Float fy = Math.Cos(PlayerRef.GetAngleZ())
	Float px = PlayerRef.GetPositionX()
	Float py = PlayerRef.GetPositionY()
	ObjectReference best = None
	Float bestDot = -2.0
	ObjectReference nearest = None
	Float nearestD = 1000000.0
	Int n = CacheMarkers.Length + SpawnMarkers.Length
	Int skipped = 0
	Int i = 0
	While i < n
		ObjectReference m
		If i < CacheMarkers.Length
			If CacheUsed && i < CacheUsed.Length && CacheUsed[i]
				m = None                        ; a chest stands on this vertex: the god will not rise out of it
				skipped += 1
			Else
				m = CacheMarkers[i]
			EndIf
		Else
			m = SpawnMarkers[i - CacheMarkers.Length]
		EndIf
		Float d = 0.0
		If m != None
			d = m.GetDistance(PlayerRef)
		EndIf
		If m != None && d >= MANIFEST_MIN
			If d < nearestD
				nearest = m
				nearestD = d
			EndIf
			If d <= MANIFEST_MAX
				Float dot = (fx * (m.GetPositionX() - px) + fy * (m.GetPositionY() - py)) / d
				If dot > bestDot
					best = m
					bestDot = dot
				EndIf
			EndIf
		EndIf
		i += 1
	EndWhile
	If best == None
		best = nearest
	EndIf
	If best == None
		best = SpawnMarkers[0]
	EndIf
	Debug.Trace("ZFW: manifest spot " + best + " at " + (best.GetDistance(PlayerRef) as Int) + " units, " + skipped + " cache markers with chests skipped")
	Return best
EndFunction

Function ManifestBegin(Int aiKind, ObjectReference akSpot)
	{The fog closes on the spot: the manifest weather (accelerated), Nocturnal's floor rumble, four mist swirls round it,
	 the god's own light over it and the beam standing on it. Forms by FormID (see MANIFEST_MIN).}
	Weather w = Game.GetFormFromFile(ID_MANIFEST_WEATHER, PLUGIN_FILE) as Weather
	If w != None
		w.SetActive(True, True)
	EndIf
	Sound rumble = Game.GetFormFromFile(ID_MANIFEST_RUMBLE, "Skyrim.esm") as Sound
	If rumble != None
		rumble.Play(akSpot)
	EndIf
	Float x = akSpot.GetPositionX()
	Float y = akSpot.GetPositionY()
	Float z = akSpot.GetPositionZ()
	ClearManifestFX()
	Form mist = Game.GetFormFromFile(ID_MANIFEST_MIST, "Skyrim.esm")
	If !ManifestFX
		ManifestFX = new ObjectReference[4]
	EndIf
	Int i = 0
	While i < ManifestFX.Length && mist != None
		ObjectReference m = akSpot.PlaceAtMe(mist, 1, False, True)
		If m != None
			Float ang = 90.0 * i + Utility.RandomFloat(-30.0, 30.0)
			m.SetPosition(x + MANIFEST_MIST_RING * Math.Sin(ang), y + MANIFEST_MIST_RING * Math.Cos(ang), z + 4.0)
			m.SetAngle(0.0, 0.0, Utility.RandomFloat(0.0, 360.0))
			m.SetScale(1.6)
			m.Enable(True)
			ManifestFX[i] = m
		EndIf
		i += 1
	EndWhile
	FormList lights = Game.GetFormFromFile(ID_MANIFEST_LIGHTS, PLUGIN_FILE) as FormList
	If lights != None
		Light l = lights.GetAt(aiKind) as Light
		If l != None
			ManifestLightRef = akSpot.PlaceAtMe(l, 1, False, True)
			If ManifestLightRef != None
				ManifestLightRef.SetPosition(x, y, z + 140.0)
				ManifestLightRef.Enable()
			EndIf
		EndIf
	EndIf
	Activator beam = Game.GetFormFromFile(ID_MANIFEST_BEAM, PLUGIN_FILE) as Activator
	If beam != None
		ManifestBeamRef = akSpot.PlaceAtMe(beam, 1, False, True)
		If ManifestBeamRef != None
			ManifestBeamRef.SetAngle(0.0, 0.0, 0.0)
			ManifestBeamRef.SetPosition(x, y, z + MANIFEST_BEAM_LENGTH)
			ManifestBeamRef.Enable(True)
		EndIf
	EndIf
	Debug.Trace("ZFW: the fog closes on (" + (x as Int) + ", " + (y as Int) + "); weather " + (w != None) + ", beam " + (ManifestBeamRef != None) + ", light " + (ManifestLightRef != None) + ", mist " + (mist != None))
EndFunction

Function ManifestEnd()
	{The shape has landed (or the run ended): the beam and light fade out now and are deleted on a later tick
	 (DoomRef), the wave's own weather comes back. The mist stays.}
	DoomRef(ManifestBeamRef, True)
	ManifestBeamRef = None
	DoomRef(ManifestLightRef, True)
	ManifestLightRef = None
	RestoreDarkness()
EndFunction

Function ClearManifestFX()
	If !ManifestFX
		Return
	EndIf
	Int i = 0
	While i < ManifestFX.Length
		DoomRef(ManifestFX[i], True)
		ManifestFX[i] = None
		i += 1
	EndWhile
EndFunction

Function RestoreDarkness()
	{The wave's light back in force after the manifest weather, accelerated (2026-11-29: at the weather's own pace the
	 manifest murk stood over the whole of Tyr's fight). On a Lightborn wave that is the wood's own light (ApplyDarkness).}
	If DarkTier < 0 || Darkness == None
		Return
	EndIf
	Weather w = Darkness.GetAt(DarkTier) as Weather
	If w != None
		w.SetActive(True, True)
	EndIf
EndFunction

Function SayLine(Actor akActor, Int aiGate, Topic akTopic)
	{A scripted line: the gate global opens the INFO (Misc Idle topics, GetIsID + GetGlobalValue), Say picks it.}
	If akActor == None || akTopic == None || akActor.IsDead() || SayGate == None
		Return
	EndIf
	SayGate.SetValue(aiGate)
	akActor.Say(akTopic)
	Utility.Wait(0.5)
	SayGate.SetValue(0)
EndFunction

Function RemoveBlessings()
	{Every ZFW_LB_Bless* off the player. Nothing grants them since 2026-12-08 night (curator: "remove the buffs the lightborn
	 give you after killing them"); the records stay so a save that holds one from an older build loses it here: at the
	 run's start and end and on every load outside a run.}
	If Blessings == None
		Return
	EndIf
	Int i = 0
	While i < Blessings.GetSize()
		Spell bless = Blessings.GetAt(i) as Spell
		If bless != None && PlayerRef.HasSpell(bless)
			PlayerRef.RemoveSpell(bless)
		EndIf
		i += 1
	EndWhile
EndFunction

Function BossMusic(Bool abOn, Int aiKind = -1)
	{The Lightborn waves' music (curator, 2026-11-21): the god's theme goes on the music stack as it starts to manifest
	 and comes off when it dies or the run ends. Added once, removed once (BossMusicOn); Remove on a type that is not on
	 the stack is harmless. OnGameLoaded puts it back after a load mid-fight. Since 2026-12-07 each god has its own
	 (LightbornTheme; BossTheme remembers which went on, so the same one comes off).}
	MusicType theme = None
	If abOn && !BossMusicOn
		theme = LightbornTheme(aiKind)
		If theme == None
			Return
		EndIf
		theme.Add()
		BossTheme = theme
		BossMusicOn = True
		Debug.Trace("ZFW: boss music on: " + theme + " (Lightborn " + aiKind + ")")
	ElseIf !abOn && BossMusicOn
		theme = BossTheme
		If theme == None
			theme = LightbornMusic
		EndIf
		If theme != None
			theme.Remove()
		EndIf
		BossTheme = None
		BossMusicOn = False
		Debug.Trace("ZFW: boss music off")
	EndIf
EndFunction

MusicType Function LightbornTheme(Int aiKind)
	{The music type of Lightborn aiKind: FLST ZFW_LB_MusicTypes (tools/07, kind order, read by FormID: no quest property),
	 LightbornMusic (Tyr's) when the list or the entry is missing.}
	FormList types = Game.GetFormFromFile(0x4312, PLUGIN_FILE) as FormList
	If types != None && aiKind >= 0 && aiKind < types.GetSize()
		MusicType t = types.GetAt(aiKind) as MusicType
		If t != None
			Return t
		EndIf
	EndIf
	Return LightbornMusic
EndFunction

Function RunMusic(Bool abOn)
	{The run's fight music (curator, 2026-11-21: "Yes, add it"): WaveMusic goes on the music stack as the player arrives
	 in the wood and comes off when the run ends. Added once, removed once (RunMusicOn).}
	If WaveMusic == None
		Return
	EndIf
	If abOn && !RunMusicOn
		WaveMusic.Add()
		RunMusicOn = True
		Debug.Trace("ZFW: run music on")
	ElseIf !abOn && RunMusicOn
		WaveMusic.Remove()
		RunMusicOn = False
		Debug.Trace("ZFW: run music off")
	EndIf
EndFunction

Function LightbornCleanup()
	BossMusic(False)
	ClearManifestFX()
	ManifestEnd()
	If LightbornRef != None
		(LightbornRef as ZFW_LightbornScript).Finish()
	EndIf
	If LightbornRef2 != None
		(LightbornRef2 as ZFW_LightbornScript).Finish()
	EndIf
	If LightbornKind == 3 || LightbornKind2 == 3
		UnregisterForAnimationEvent(PlayerRef, "TKDodgeForward")
		UnregisterForAnimationEvent(PlayerRef, "TKDodgeBack")
		UnregisterForAnimationEvent(PlayerRef, "TKDodgeLeft")
		UnregisterForAnimationEvent(PlayerRef, "TKDodgeRight")
	EndIf
	LightbornRef = None
	LightbornKind = -1
	LightbornRef2 = None
	LightbornKind2 = -1
EndFunction

Function PrepareMinion(Actor akActor, Float afHealth, Bool abGhost)
	{A Lightborn's summon: the arena faction like every spawn, scaled Health, the ghost shader for memories.}
	Prepare(akActor, False, False)
	If afHealth != 1.0
		akActor.SetActorValue("Health", akActor.GetBaseActorValue("Health") * afHealth)
	EndIf
	If abGhost && GhostAbility != None
		akActor.AddSpell(GhostAbility, False)
	EndIf
EndFunction

ActorBase Function MemoryBase()
	{A regular of the theme fought last: what Saldrin turns against the player.}
	If LastTheme == None
		Return None
	EndIf
	FormList regulars = LastTheme.GetAt(0) as FormList
	If regulars == None || regulars.GetSize() == 0
		Return None
	EndIf
	Return PickBase(regulars)
EndFunction

ActorBase Function PickBase(FormList akPool)
	{A random base from a theme pool. An entry that is itself a FormList (the UNSENT_* lists) counts as one weighted entry and
	 is picked inside; an empty one is re-rolled, so without Zenderal - Necromancers.esp the pool is its Enderal entries.}
	If akPool == None || akPool.GetSize() == 0
		Return None
	EndIf
	Int tries = 0
	While tries < 8
		Form f = akPool.GetAt(Utility.RandomInt(0, akPool.GetSize() - 1))
		FormList sub = f as FormList
		If sub != None
			If sub.GetSize() > 0
				f = sub.GetAt(Utility.RandomInt(0, sub.GetSize() - 1))
			Else
				f = None
			EndIf
		EndIf
		ActorBase b = f as ActorBase
		If b != None
			Return b
		EndIf
		tries += 1
	EndWhile
	Return None
EndFunction

Function FillUnsent()
	{The UNSENT_* lists: back to the plugin's (empty), then the Unsent by FormID from UNSENT_FILE when it is loaded (a
	 FormList's runtime entries live in the save, so an older run's entries are dropped first). Regulars: tier III (level 30)
	 necromancers 0x90C-F, soulbinders 0x910-3, death knights 0x924-7, champions 0x92C-F and tier II (18) squires 0x91C-F,
	 acolytes 0x904-7; elites: tier IV (44) soulbinders 0x914-7, death knights 0x928-B, champions 0x930-3; lords: the two
	 Seconds of the Unsent 0x934-5 (plain copies: the rites' essential Second is a quest alias on its own ref).}
	FormList regs = Game.GetFormFromFile(ID_UNSENT_REGULARS, PLUGIN_FILE) as FormList
	FormList elites = Game.GetFormFromFile(ID_UNSENT_ELITES, PLUGIN_FILE) as FormList
	FormList lords = Game.GetFormFromFile(ID_UNSENT_LORDS, PLUGIN_FILE) as FormList
	If regs == None || elites == None || lords == None
		Debug.Trace("ZFW: the Unsent lists are missing from " + PLUGIN_FILE)
		Return
	EndIf
	regs.Revert()
	elites.Revert()
	lords.Revert()
	If !Game.IsPluginInstalled(UNSENT_FILE)
		Debug.Trace("ZFW: " + UNSENT_FILE + " is not loaded: the undead waves bring no Unsent")
		Return
	EndIf
	Int n = AddUnsent(regs, 0x90C, 4) + AddUnsent(regs, 0x910, 4) + AddUnsent(regs, 0x924, 4) + AddUnsent(regs, 0x92C, 4) + AddUnsent(regs, 0x91C, 4) + AddUnsent(regs, 0x904, 4)
	Int e = AddUnsent(elites, 0x914, 4) + AddUnsent(elites, 0x928, 4) + AddUnsent(elites, 0x930, 4)
	Int l = AddUnsent(lords, 0x934, 2)
	Debug.Trace("ZFW: the Unsent join the undead waves: " + n + " regulars, " + e + " elites, " + l + " lords from " + UNSENT_FILE)
EndFunction

Int Function AddUnsent(FormList akList, Int aiFirst, Int aiCount)
	Int i = 0
	Int added = 0
	While i < aiCount
		ActorBase b = Game.GetFormFromFile(aiFirst + i, UNSENT_FILE) as ActorBase
		If b != None
			akList.AddForm(b)
			added += 1
		EndIf
		i += 1
	EndWhile
	Return added
EndFunction

Function PlayerCastSpell(Form akSpell)
	{The player alias reports every cast: Light Magic (Restoration) is the sin of healing, any other school sorcery.}
	If IrlandaRef() == None
		Return
	EndIf
	Spell cast = akSpell as Spell
	If cast == None
		Return
	EndIf
	MagicEffect m = cast.GetNthEffectMagicEffect(0)
	If m == None
		Return
	EndIf
	String skill = m.GetAssociatedSkill()
	If skill == "Restoration"
		PlayerSinned(0)
	ElseIf skill != ""
		PlayerSinned(1)
	EndIf
EndFunction

Function PlayerDrankPotion()
	PlayerSinned(0)
EndFunction

Event OnAnimationEvent(ObjectReference akSource, String asEventName)
	If akSource == PlayerRef
		PlayerSinned(2)
	EndIf
EndEvent

Function PlayerSinned(Int aiSin)
	{Irlanda's judgement: 0 healing (he takes the heal back), 1 sorcery (a judgement beam), 2 dodging (binding
	 chains); each once per SIN_COOLDOWN.}
	Actor irl = IrlandaRef()
	If irl == None || !Running
		Return
	EndIf
	If !SinAt
		SinAt = new Float[3]
	EndIf
	Float now = Utility.GetCurrentRealTime()
	Float cooldown = SIN_COOLDOWN
	If aiSin == 2
		cooldown = CHAINS_COOLDOWN
	EndIf
	If now - SinAt[aiSin] < cooldown
		Return
	EndIf
	SinAt[aiSin] = now
	If aiSin == 0
		PlayerRef.PlaceAtMe(ManifestBurst)
		PlayerRef.DamageActorValue("Health", 0.08 * PlayerRef.GetBaseActorValue("Health"))
		irl.RestoreActorValue("Health", 0.08 * irl.GetBaseActorValue("Health"))
		AbilityBanner("irlanda_heal")
	ElseIf aiSin == 1
		Spell beam = Game.GetFormFromFile(0xA3C, "Zenderal - Prophecy.esp") as Spell   ; Hallowed Flare
		If beam == None
			beam = Game.GetFormFromFile(0xDB6A, "Skyrim.esm") as Spell                ; Blazing Spark (Rank VI)
		EndIf
		If beam != None
			beam.Cast(irl, PlayerRef)
		EndIf
		AbilityBanner("irlanda_sorcery")
	Else
		BindingChains.Cast(irl, PlayerRef)
		AbilityBanner("irlanda_flee")
	EndIf
EndFunction

Actor Function IrlandaRef()
	{The living Irlanda of this wave, alone or in a pair (2026-12-08 night), else None.}
	If LightbornKind == 3 && LightbornRef != None && !LightbornRef.IsDead()
		Return LightbornRef
	EndIf
	If LightbornKind2 == 3 && LightbornRef2 != None && !LightbornRef2.IsDead()
		Return LightbornRef2
	EndIf
	Return None
EndFunction

Function Wear(Actor akActor, String asFile, Int aiId)
	Form f = Game.GetFormFromFile(aiId, asFile)
	If f == None
		Return
	EndIf
	akActor.AddItem(f, 1, True)
	akActor.EquipItem(f, True, True)
EndFunction

Function Arm(Actor akActor, String asFile, Int aiId, Int aiHand)
	Weapon w = Game.GetFormFromFile(aiId, asFile) as Weapon
	If w == None
		Debug.Trace("ZFW: no weapon " + aiId + " in " + asFile)
		Return
	EndIf
	akActor.AddItem(w, 1, True)
	akActor.EquipItemEx(w, aiHand, True, False)
EndFunction

Function Give(Actor akActor, String asFile, Int aiId, Int aiCount)
	Form f = Game.GetFormFromFile(aiId, asFile)
	If f != None
		akActor.AddItem(f, aiCount, True)
	EndIf
EndFunction

Function Learn(Actor akActor, String asFile, Int aiId, String asFallbackFile, Int aiFallbackId)
	Spell sp = SpellOf(asFile, aiId, asFallbackFile, aiFallbackId)
	If sp != None
		akActor.AddSpell(sp, False)
	EndIf
EndFunction

Function Unlearn(Actor akActor, String asFile, Int aiId)
	{A spell a kind's AI no longer holds, taken off the actor if it has it (LightbornUnlearn, generated; a god loaded from an
	 older save keeps what Learn gave it, so the Lightborn script calls this on its first tick).}
	Spell sp = Game.GetFormFromFile(aiId, asFile) as Spell
	If sp != None && akActor.HasSpell(sp)
		akActor.RemoveSpell(sp)
		Debug.Trace("ZFW: " + akActor.GetDisplayName() + " unlearns " + sp.GetName())
	EndIf
EndFunction

Spell Function SpellOf(String asFile, Int aiId, String asFallbackFile, Int aiFallbackId)
	{A spell by plugin file and FormID, the fallback's when that plugin is not loaded: Learn's lookup, also for the bolts
	 a Lightborn's script throws itself (LightbornBolt, generated).}
	Spell sp = Game.GetFormFromFile(aiId, asFile) as Spell
	If sp == None
		sp = Game.GetFormFromFile(aiFallbackId, asFallbackFile) as Spell
	EndIf
	Return sp
EndFunction

; === LIGHTBORN GEAR (generated by tools/07) BEGIN ===
Function LightbornGear(Int aiKind, Actor akActor)
	{GENERATED by tools/07 from LIGHTBORN: what each Lightborn wears, wields and casts, by plugin file and
	 FormID (nothing mastered). Wear/Arm/Learn skip a missing plugin; Learn falls back on an Enderal spell.}
	If aiKind == 0
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x801)   ; tyrant default body
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x80B)   ; tyrant default arm
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x80D)   ; tyrant default armor
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x80E)   ; tyrant default boots
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x80F)   ; tyrant default bracers
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x811)   ; tyrant default belt
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x812)   ; tyrant default mask
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x813)   ; tyrant default hip
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x814)   ; tyrant default legs
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x815)   ; tyrant default shoulders
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x817)   ; tyrant default gloves
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x819)   ; tyrant default helmet
		Arm(akActor, "[FB] Dread Sovereign Armor.esp", 0x82B, 1)
	ElseIf aiKind == 1
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xE9E)   ; sovereign default body
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xE9B)   ; sovereign default armor
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xEBB)   ; sovereign default boots
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xE9C)   ; sovereign default helmet
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xE9D)   ; sovereign default gloves
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xEA5)   ; sovereign default arm
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xEA7)   ; sovereign default shoulders
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xEA9)   ; sovereign default bracers
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xEAB)   ; sovereign default elbows
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xEAD)   ; sovereign default legs
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xEAF)   ; sovereign default hip
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xEB1)   ; sovereign default cloth
		Arm(akActor, PLUGIN_FILE, 0x4240, 1)   ; Thread of Ages
		Learn(akActor, "Supernova.esl", 0x814, "Enderal - Forgotten Stories.esm", 0xDB6A)
		Learn(akActor, "Supernova.esl", 0x815, "Enderal - Forgotten Stories.esm", 0xDB7E)
		Learn(akActor, "Supernova.esl", 0x817, "Enderal - Forgotten Stories.esm", 0xDB6A)
		Learn(akActor, "Zenderal - Fog Wood.esp", 0x4314, "Enderal - Forgotten Stories.esm", 0xDBB2)
	ElseIf aiKind == 2
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xE9E)   ; sovereign default body
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xE9B)   ; sovereign default armor
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xEBB)   ; sovereign default boots
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xE9C)   ; sovereign default helmet
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xE9D)   ; sovereign default gloves
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xEA5)   ; sovereign default arm
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xEA7)   ; sovereign default shoulders
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xEA9)   ; sovereign default bracers
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xEAB)   ; sovereign default elbows
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xEAD)   ; sovereign default legs
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xEAF)   ; sovereign default hip
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xEB1)   ; sovereign default cloth
		Arm(akActor, "[FB] Dread Sovereign Armor.esp", 0xE16, 1)
		Learn(akActor, "Triumvirate - Mage Archetypes.esp", 0x27F3B2, "Enderal - Forgotten Stories.esm", 0xDB96)
		Learn(akActor, "Triumvirate - Mage Archetypes.esp", 0x2A7C1B, "Enderal - Forgotten Stories.esm", 0xDB7E)
		Learn(akActor, "Triumvirate - Mage Archetypes.esp", 0x27F3B4, "Enderal - Forgotten Stories.esm", 0xDB6A)
		Learn(akActor, "Triumvirate - Mage Archetypes.esp", 0x423DB0, "Enderal - Forgotten Stories.esm", 0xDBB2)
	ElseIf aiKind == 3
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xE9E)   ; sovereign bronze body
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xE21)   ; sovereign bronze armor
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xEBD)   ; sovereign bronze boots
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xE3B)   ; sovereign bronze helmet
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xE3D)   ; sovereign bronze mask
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xE33)   ; sovereign bronze gloves
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xE1D)   ; sovereign bronze arm
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xE49)   ; sovereign bronze shoulders
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xE29)   ; sovereign bronze bracers
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xE2D)   ; sovereign bronze elbows
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xE45)   ; sovereign bronze legs
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xE41)   ; sovereign bronze hip
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0xEB1)   ; sovereign bronze cloth
		Arm(akActor, PLUGIN_FILE, 0x4241, 1)   ; Scales of Irlanda
		Learn(akActor, "Zenderal - Prophecy.esp", 0xA3C, "Enderal - Forgotten Stories.esm", 0xDB6A)
		Learn(akActor, "Zenderal - Prophecy.esp", 0xA3E, "Enderal - Forgotten Stories.esm", 0xDB7E)
		Learn(akActor, "Zenderal - Prophecy.esp", 0xA40, "Enderal - Forgotten Stories.esm", 0xDB96)
		Learn(akActor, "Zenderal - Prophecy.esp", 0xA3A, "Enderal - Forgotten Stories.esm", 0xF4FD)
		Learn(akActor, "Skyrim.esm", 0xDBB2, "Enderal - Forgotten Stories.esm", 0xDBB2)
		Learn(akActor, "Skyrim.esm", 0xF4FD, "Enderal - Forgotten Stories.esm", 0xF4FD)
		Learn(akActor, "Skyrim.esm", 0xDB76, "Enderal - Forgotten Stories.esm", 0xDB76)
	ElseIf aiKind == 4
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x801)   ; tyrant bronze body
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x830)   ; tyrant bronze arm
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x834)   ; tyrant bronze armor
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x848)   ; tyrant bronze boots
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x84A)   ; tyrant bronze bracers
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x846)   ; tyrant bronze belt
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x850)   ; tyrant bronze hip
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x852)   ; tyrant bronze legs
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x854)   ; tyrant bronze shoulders
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x84C)   ; tyrant bronze gloves
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x821)   ; tyrant bronze helmet
		Arm(akActor, PLUGIN_FILE, 0x4242, 1)   ; Golden River
		Arm(akActor, "AdventurerFlintlockPack.esp", 0x838, 2)   ; Flintlock Pistol, left hand
		Give(akActor, "Zenderal - Flintlock Overhaul.esp", 0x800, 60)   ; bullets
		Learn(akActor, "KittySpellPack01.esl", 0x821, "Enderal - Forgotten Stories.esm", 0xDB7E)
		Learn(akActor, "KittySpellPack01.esl", 0x827, "Enderal - Forgotten Stories.esm", 0xDBB2)
		Learn(akActor, "KittySpellPack01.esl", 0x82A, "Enderal - Forgotten Stories.esm", 0xDB6A)
		Learn(akActor, "KittySpellPack01.esl", 0x829, "Enderal - Forgotten Stories.esm", 0xDB7E)
		Learn(akActor, "KittySpellPack01.esl", 0x82C, "Enderal - Forgotten Stories.esm", 0xDB6A)
		Learn(akActor, "KittySpellPack01.esl", 0x831, "Enderal - Forgotten Stories.esm", 0xDBB2)
	ElseIf aiKind == 5
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x801)   ; tyrant dark body
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x831)   ; tyrant dark arm
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x835)   ; tyrant dark armor
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x849)   ; tyrant dark boots
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x84B)   ; tyrant dark bracers
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x847)   ; tyrant dark belt
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x851)   ; tyrant dark hip
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x853)   ; tyrant dark legs
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x855)   ; tyrant dark shoulders
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x84D)   ; tyrant dark gloves
		Arm(akActor, PLUGIN_FILE, 0x4243, 1)   ; Last Rite
		Learn(akActor, "Aero.esl", 0x867, "Enderal - Forgotten Stories.esm", 0xDB96)
		Learn(akActor, "Aero.esl", 0x868, "Enderal - Forgotten Stories.esm", 0xDB7E)
		Learn(akActor, "Aero.esl", 0x86F, "Enderal - Forgotten Stories.esm", 0xDBB2)
		Learn(akActor, "Aero.esl", 0x86A, "Enderal - Forgotten Stories.esm", 0xDB6A)
		Learn(akActor, "Skyrim.esm", 0xDB98, "Enderal - Forgotten Stories.esm", 0xDB98)
		Learn(akActor, "Skyrim.esm", 0xDB96, "Enderal - Forgotten Stories.esm", 0xDB96)
		Learn(akActor, "Skyrim.esm", 0xDB88, "Enderal - Forgotten Stories.esm", 0xDB88)
	ElseIf aiKind == 6
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x801)   ; tyrant dark body
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x831)   ; tyrant dark arm
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x835)   ; tyrant dark armor
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x849)   ; tyrant dark boots
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x84B)   ; tyrant dark bracers
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x847)   ; tyrant dark belt
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x84F)   ; tyrant dark mask
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x851)   ; tyrant dark hip
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x853)   ; tyrant dark legs
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x855)   ; tyrant dark shoulders
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x84D)   ; tyrant dark gloves
		Wear(akActor, "[FB] Dread Sovereign Armor.esp", 0x822)   ; tyrant dark helmet
		Arm(akActor, PLUGIN_FILE, 0x4244, 1)   ; Guardian's Oath
		Wear(akActor, "Skyrim.esm", 0x13C557)   ; shield
		Learn(akActor, "Ghostlight.esl", 0x869, "Enderal - Forgotten Stories.esm", 0xDB6A)
		Learn(akActor, "Ghostlight.esl", 0x86A, "Enderal - Forgotten Stories.esm", 0xDB7E)
		Learn(akActor, "Ghostlight.esl", 0x86B, "Enderal - Forgotten Stories.esm", 0xDBB2)
		Learn(akActor, "Ghostlight.esl", 0x86C, "Enderal - Forgotten Stories.esm", 0xDB7E)
		Learn(akActor, "Ghostlight.esl", 0x828, "Enderal - Forgotten Stories.esm", 0xF4FD)
		Learn(akActor, "Skyrim.esm", 0xDB76, "Enderal - Forgotten Stories.esm", 0xDB76)
	EndIf
EndFunction

Spell Function LightbornBolt(Int aiKind)
	{GENERATED by tools/07 from LIGHTBORN (bolt): the spell a kind's script throws itself (ZFW_LightbornScript.BoltTick),
	 its AI learning no spell (ai_spells False). None for the other kinds. By plugin file and FormID, Enderal fallback.}
	If aiKind == 0
		Return SpellOf("KittySpellPack02.esl", 0x804, "Enderal - Forgotten Stories.esm", 0xDB7E)
	ElseIf aiKind == 2
		Return SpellOf("Zenderal - Fog Wood.esp", 0x4300, "Enderal - Forgotten Stories.esm", 0xDB6A)
	EndIf
	Return None
EndFunction

Function LightbornUnlearn(Int aiKind, Actor akActor)
	{GENERATED by tools/07 from LIGHTBORN (unlearn): spells a kind's AI no longer holds, taken off a god loaded from an
	 older save (ZFW_LightbornScript's first tick). 2026-11-29: Morala's Boon VI and Flash Heal; her healing is the growths' alone.}
	If aiKind == 1
		Unlearn(akActor, "Supernova.esl", 0x810)
	ElseIf aiKind == 2
		Unlearn(akActor, "Skyrim.esm", 0xDB76)
		Unlearn(akActor, "Skyrim.esm", 0x47FFF)
	ElseIf aiKind == 3
		Unlearn(akActor, "Zenderal - Prophecy.esp", 0xA43)
	ElseIf aiKind == 6
		Unlearn(akActor, "Ghostlight.esl", 0x821)
	EndIf
EndFunction

Function AbilityBanner(String asKey)
	{GENERATED by tools/07 from ABILITY_BANNERS: the large wave-style text for a Lightborn ability, by key (ShowAbility on
	 objective OBJ_ABILITY0 + n).}
	If asKey == "tyr_shieldwall"
		ShowAbility(100)
	ElseIf asKey == "tyr_archers"
		ShowAbility(101)
	ElseIf asKey == "tyr_champions"
		ShowAbility(102)
	ElseIf asKey == "tyr_standard"
		ShowAbility(103)
	ElseIf asKey == "tyr_timebend"
		ShowAbility(104)
	ElseIf asKey == "esara_drag"
		ShowAbility(105)
	ElseIf asKey == "esara_rewind"
		ShowAbility(106)
	ElseIf asKey == "esara_rewind_broken"
		ShowAbility(107)
	ElseIf asKey == "esara_rewind_done"
		ShowAbility(108)
	ElseIf asKey == "esara_mark"
		ShowAbility(109)
	ElseIf asKey == "morala_growths"
		ShowAbility(110)
	ElseIf asKey == "irlanda_ward"
		ShowAbility(111)
	ElseIf asKey == "irlanda_ward_down"
		ShowAbility(112)
	ElseIf asKey == "irlanda_heal"
		ShowAbility(113)
	ElseIf asKey == "irlanda_sorcery"
		ShowAbility(114)
	ElseIf asKey == "irlanda_flee"
		ShowAbility(115)
	ElseIf asKey == "saldrin_doubles"
		ShowAbility(116)
	ElseIf asKey == "saldrin_memories"
		ShowAbility(117)
	ElseIf asKey == "erodan_behind"
		ShowAbility(118)
	ElseIf asKey == "erodan_spent"
		ShowAbility(119)
	ElseIf asKey == "malphas_pillars"
		ShowAbility(120)
	ElseIf asKey == "malphas_open"
		ShowAbility(121)
	ElseIf asKey == "malphas_bless_far"
		ShowAbility(122)
	ElseIf asKey == "malphas_bless"
		ShowAbility(123)
	ElseIf asKey == "morala_withered"
		ShowAbility(124)
	ElseIf asKey == "morala_feeds"
		ShowAbility(125)
	ElseIf asKey == "morala_elementals"
		ShowAbility(126)
	ElseIf asKey == "saldrin_dissect"
		ShowAbility(127)
	ElseIf asKey == "saldrin_mend"
		ShowAbility(128)
	ElseIf asKey == "malphas_blight"
		ShowAbility(129)
	ElseIf asKey == "lightborn_pair"
		ShowAbility(130)
	Else
		Debug.Trace("ZFW: no banner for " + asKey)
	EndIf
EndFunction
; === LIGHTBORN GEAR END ===
