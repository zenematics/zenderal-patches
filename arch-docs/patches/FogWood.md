# FogWood

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Fog Wood.esp`
- **Block:** `0x800–0x337A`

Curator's design (2026-11-05): a build-testing arena, endless waves in an always-dark, fog-filled woodland generated from scratch: 6x6 cells of gently rolling grass under 2,061 pines (own worldspace `ZFW_FogWood`), trees on the vertices of a generated 256-unit navmesh lattice with a hole cut round each trunk and lanes >= 2 triangles wide, cross-cell edge links, NVGD grid built SureAI's way, NAVI override `000802:FS` with only our entries; 12 spawn markers on a ring. **Full plugin, not ESL: as ESL its new cells had no terrain** (player fell through). Practice deaths, fixed level ladder, no EP/loot. **Entry since 2026-11-15: the Rogue, Dakeyras since 2026-11-19, shown as "Dakeyras the Fogwalker" since 2026-11-28** (`0x81F`-`0x826`, hair `0x839`; the curator's RaceMenu preset as his face record - race Half Qyranian, HPH/Brows/Beards of Power parts, so the plugin masters those three - the face put on him at runtime by RaceMenu's `CharGen.LoadCharacterPresetEx` from the shipped `.jslot` (`ApplyDakeyrasFace`; `ZFW_Dakeyras.jslot` = the curator's preset rewritten by `tools/06` so its ESL-plugin goatee resolves, face version 2, unverified; the list's Creation Kit exits at launch, so no baked facegen); `tools/04` installs a head export as facegen if that ever fails; Set of the Tracker minus the hood, cuirass `0x83B` on mask-hidden mesh copies from `tools/05`; ghost, Foolhardy, own sit package `0x83C` without combat interrupts, re-seated by the idle tick whenever not sitting; `ROGUE_VERSION` 4 = the rock's south-west edge facing the road, per the curator's drawing, verified in game 2026-11-19; level 90, a Flintlock Pistol + bullets + Steel Dagger and 26 Trickster/Blade Dancer perks given by script, the goatee forced with `ChangeHeadPart`, 2026-11-20, unverified; the pistol is an **IED custom display** on holster node `ZenPistolRight` (`GEAR_VERSION` 6), not worn: worn, it hung on his back through five builds - IED's gear positioning skips him (the holster node sits at his hip with none of IED's offset, cause open) and RaceMenu node destinations never moved the staff node; **IED's Papyrus API takes a loaded plugin's FILE NAME as `asPlugin`** (`"ZFW"` made every call a silent no-op); display unverified) sitting on the boulder `RockL05 0548FA` beside the hay cart on the road 540 units south-west of the Castle Bleakstar road sign in Dark Valley (`ROGUE_VERSION` 3; the fence base by the sign until 2026-11-19) (`032FEA`, cell `WaldTuerme 001D6C`), placed by script with an `InvisibleChairMarker` seat (forms by `GetFormFromFile`, no quest restart needed; **the first build placed both disabled and never enabled them, invisible 11-15 to 11-19; fixed, `ROGUE_VERSION` 2 seats him at the wall's front edge, a 10 s idle tick logs his sit state once per load; log-verified sitting on the wall 2026-11-19 18:46: a chair marker with no navmesh under it works once the actor is moved onto it; **PO3 `SetLinkedRef` does not survive a save/load** - his sit package targets the linked ref, so after a load he sandboxed away and the watchdog could not re-seat him (2026-11-20); re-linked every pass since**; 15 lines since 2026-11-19 (`0x827`-`0x838`: 3 random hellos, 2 goodbyes, 3 lore topics, and *Take me* refused through GLOB `ZFW_GodMode`, which the script sets as the dialogue menu opens); all 15 carry the curator's Motion Array recordings (texts are the curator's final words): `tools/03` installs `.wav`/`.mp3` as `.fuz`, see [`workspace/voice-files.md`](../workspace/voice-files.md)) and spoken to (five top-level topics on the arena quest; the *Take me* response's TopicInfo fragment starts the run); the Vyn stone of older saves is deleted on load (`RetireStone`; it stood in the pine forest at cell (-18, 8) until then). Arena (`tools/02` + 5 scripts): themed hordes (**mixed since 2026-12-08** (curator: "more varied with different enemies grouped into themes"): 12 of the 26 themes are now a region's mix - the Undead Host in three tiers (fleshless + Lost Ones; warbands; withered dead + **the Unsent** of `Zenderal - Necromancers.esp`, read by file at run start into the empty FLSTs `0x83E`-`0x840`, a nested FLST in a pool = one weighted entry, `PickBase`; no master), Beasts of the Heartland (Forest Elemental + bears, wolves, crawlers, cats), Arps of the Marsh, Sands of the Powder Desert, Wardens of the Starling Vault, Vatyr Beastmasters, Entropists and their Oorbayas, Beasts of the Frostcliffs, The Restless Dead, The Fog's Legion; every spawn gets hidden PERK `ZFW_HordePerk 0x841` in `Prepare`: attack damage and spell magnitude x0 against the arena faction (target tab), so a mixed wave hurts only the player, companions and summons - IgnoreFriendlyHits only stopped the fight; unverified; 2026-11-06: ONE creature kind per wave, 26 themes in 5 tiers incl. bandits, Wild Mages, mercenaries and Apothecarius ghosts, 20 + 2/wave, cap 30, smaller packs for trolls/bears/giants; elites 1 + 1 per 3 waves, up to 5, from the theme's own list: Lords of the Lost Ones (Enderal's lich) with undead, Arp shamans with goblins, new werewolves `0x4100–0x4102` (Skyrim's WerewolfBeastRace, which Enderal keeps; wolf packs are 50/50 wolves and Young Werewolves L15, full werewolves as elites, the Alpha as boss) with wolves; a boss every 5th from the theme's boss list; no elementals (musket hits on an elite Ice Elemental mostly didn't register, open), no goblin shamans (lightning crash); skeleton waves only from vanilla-race Fleshless Lost Ones, never Mihail's race (Enemy Density's horde crashes; `tools/02` warns); **no all-frost horde since 2026-12-07 night** (curator: frost empties the player's Stamina): the Spirits theme's Crystal Ghosts (Ice Wraiths) are out of the regulars (2 Conjured Guardians : 1 Ancestral Spirit), kept only as elites **capped at 2** through the theme list's optional [5] GLOB `ZFW_EliteCapTwo 0x83D` (Restless Spirits' Ice Storm monks too; `ELITE_CAP` in `tools/02`); the L30/L40 guardian ghosts can't stand in (Lost Ones Revised re-races them onto Mihail's); every other theme's regulars checked frost-free; spawned disabled, one faction that is **Ally to itself** (members of one faction are NOT allies by default: 102 Enderal factions declare Ally to themselves; without it the spawns were neutral and every stray hit started a fight, 3 tests) + `IgnoreFriendlyHits`, `StartCombat(player)` again every second when idle/searching/other target = always chasing; **masters `Zenderal - Goblins.esp`**); the player leaves `EPFaction 039DCE` for the run (no kill EP) and corpses are stripped, then get the player's ammo (PE `GetEquippedAmmo`, or Flintlock bullets by `GetFormFromFile`) and, for elites/bosses, potions; essential player, bleedout ends the run at the stone (alias `OnEnterBleedout` + the loop's `IsBleedingOut`; `cqf ZFW_Arena EndRun true` from the console); loot dropped on the ground (tiered Health/Mana potions, Ambrosia, equipped ammo + Flintlock bullets when a pistol is carried); Fogbound Caches `0x81A` (6 chests at the start, 3 per boss wave, on 40 clear-vertex markers `0x962–0x989` from `tools/01` - a navmesh snap landed one in a trunk: the lattice keeps tree vertices; health/mana/stamina/Ambrosia + Enderal's Protection potions `0x81B`); wave banners are quest objectives with `<Global=>`/`<Alias=>` text replacement (`0x818`-`0x819`); 40 spawn aliases log spawn-on-spawn hits (infighting cause still open, 2026-11-06). First tester report 2026-11-07 (lost enemies, items gone, no wave 3, ghosts infighting): the loop now registers its next tick FIRST (an error in `OnUpdate` used to end the waves) **under an `InTick` guard (2026-11-09: Papyrus events run on their own threads, so the unguarded version spawned a second theme while the first was still placing)**, the last 3 are gathered to the player after 20 s without a kill, caches return the player's deposits, entry message warns that unlooted drops are swept. Spawn aliases carry a sandbox package (`PackageData`, 2026-11-09): the Vagrant `02F48C`'s own `_DefaultSitLinkedRef` has `InterruptOverride: Combat`, ran instead of combat, and she stood still. Generated (`tools/01`+`02`). Ships inside **Patch Collection** since 2026-11-06 (list 0.9.4; deploy there, not to a standalone mod). Space verified in game 2026-11-05 (save loads, creatures path); first arena loop ran 2026-11-05; themed build unverified. **Co-op (2026-11-10):** `SweepCorpses` dooms every dead arena-faction actor in the wood, listed or not - Skyrim Together hands a corpse the host deleted to another player and sends it back as a dead spawn (89 at one run's start), and synced kills (killer None) paid the host EP until the EP fork's gate; the Skyrim Together deletion fix is its own task. **The stone during a run (2026-11-15):** `RunMsg 0x81E` (`QUEST_VERSION` 3), **since 2026-11-20 *Call them to the stone*: every living spawn and Lightborn minion is set on a ring round the stone (320 / 440 units, inside tools/01's trunk-free `ENTRY_CLEAR` square) and the wave goes on** (until then it wiped the wave and spawned the next; curator: the stone must never clear a wave); between waves it brings the next at once; a stall (no kill 60 s, <= 3 left) gathers every spawn without line of sight to the player and kills one bleeding out at 0 Health, each logged (`TraceSpawns`): three 2026-11-14 waves never cleared with one spawn left and no trace; **2026-12-07: after the gather the stone audits the books (`AuditSpawns`: deleted / no 3D beside the stone after a second move / 0 Health that will not die leave them, a disabled one is enabled, one that did not arrive is moved again; the stall path audits too) and with nothing standing forces the next wave (`ForceNextWave` -> `WaveCleared`, 3 s): 'waves are getting stuck again even after calling enemies to the stone'; and `OnGameLoaded` rebases a loaded run's clocks and flags (`Busy`, `ManifestStarted`, `NextWaveAt`...: a save during a Lightborn's rise left `Manifesting` on the old session's clock, which restarts at 0, so every tick returned early for good - 'users reporting dead waves with nothing spawning'), and a disabled living spawn is enabled each tick; **evening, 'nothing spawning on a fresh run' (users): no cause in the shipped data (2.7.1 = the live build minus the audit; markers persistent and unchanged since the first commit; co-op's 0012 cannot see a disabled placement), so the one machine-dependent hole is closed - a wave's placing that outlasts TICK_TIMEOUT let the takeover tick start a second wave on top, its slots overwritten (`Placing` / `PLACE_TIMEOUT` 120 s) - and the next report carries evidence: the run's first log line has the script `BUILD` + co-op/dev flags, each wave logs placed/asked ('The fog brought nothing' shown at 0), the stone's activation shows/logs a status line (`RunStatus`), a wave with none loaded for 20 s is brought and audited, and `ForceRefTo` follows `Enable` (aliases without Allow Disabled). The shipped `Enderal.ini` logs Papyrus: ask reporters for `Logs\Script\Papyrus.0.log`**; **night (GreaseLord: spiders twice, another: Vatyrs; the wave CLEARED, popup seen, the next never came, player idle): between a clear and the next placing the tick only wipes (corpse Disable/Delete, drops, ground, lantern), and a latent call that never returns hangs the thread while every TICK_TIMEOUT takeover re-enters the same call on the same ref: the tick no longer waits on any Disable/Delete - `ClearCorpses` hands corpses to a wipe worker (`StartWipe` -> mod event `ZFW_Wipe` -> `OnWipe`, own thread: Doom, 1 s, DeleteDoomed, SweepCorpses, + ClearDrops/SweepGround when a wave is asked; abandoned past `WIPE_TIMEOUT` 30 s), every step records its ref (`TickStep`/`TickRef`, `WipeStep`/`WipeRef`), the takeover logs it, shows 'The fog stumbled (step)' and blacklists the ref for the run (`RememberHung`/`IsHung`: never touched again); `BUILD` 2026-12-07d**. Unverified **Second layer (2026-11-20, tools/07 after 02, block 0x4200-0x42D7): darker each wave (10 WTHR tiers; **2026-11-28: the fog stays at the wood's 2500, the colours fall to 25% by tier 10 - the tiers had never darkened, `scaled()` read every colour one hex digit late**), **one lantern post a wave since 2026-11-28, 450 + 160 x wave from the entry (cap 2400) on a golden-angle spiral, 450 apart, lattice cell centres, ground by `ZP_Aim.GroundBelow`, all kept until the run ends (40 slots); the Lightborn's landing no longer plays Nocturnal's exit clip, which sank the body into the terrain: feet measured, settled, pose snapped in the burst**, every 5th wave one of seven Lightborn (the book's Tyr, Esara, Morala, Irlanda, Saldrin, Erodan, Malphas; **each emerges (2026-11-20) over ~9 s: heavy-fog weather `ZFW_LB_Manifest`, mist, its own coloured light and Kittytail's Absolution beam on a clear vertex in front of the player, then the shape rises up out of the ground inside the beam in the vanilla Nocturnal idles Enderal's Father fight uses (origin on the vertex, so the Enter clip's pool is the earth; **never a vertex holding a Fogbound Cache since 2026-12-07 night: `ManifestSpot` skips `CacheUsed` markers, the curator's gods all rose out of chests**; 2026-11-28 afternoon, curator: "Tyr does not rise from the ground like Nocturnal" - it had faded in 160 up and drifted down), settles its feet, lands, fights (**2026-11-29: seen from the clip's first frame** - `Enable` without fade, alpha set as the events go out: the clip's rise is its first second and had passed inside the fade-in; and **Tyr's AI learns no spell**: it sheathed the hammer to cast and parked at ~300, so `BoltTick` throws his Railbolt every 9 s from 160 out, hammer in hand - `ai_spells`/`bolt` in `LIGHTBORN`, generated `LightbornBolt`; **16:15, curator: the hammer in his hand, his graph in the unarmed stance** (fist idle and fist attacks with the hammer stuck in the raised fist): `LightbornGear` equips while the actor is disabled, no graph to take the hand types, and his AI's spell swapping had re-equipped the hammer with 3D on every earlier recording - `SyncHands` re-equips each hand after the `Is3DLoaded` wait (also Saldrin's doubles), logs `graph type 0 -> 6`, and the landing line + a sheathe/draw backstop check it; `PressTick` (a dawdling melee god within 200 with no swing for 3 s swings, 35% power) stays as a backstop; **and a Lightborn wave is lit**: tier 0, the wood's own light, `RestoreDarkness` accelerated - the manifest murk had stood over the whole fight, "all the light goes away once the lightborn spawn in"); records `0x42D8`-`0x42E1` by FormID, no quest property; **knockdown-immune since 2026-11-28** (recording 14:42: Tyr, blasted off his feet, was rushed while ragdolled - the rush's MoveTo laid the body beside the player - and lay there 20 s): `SetRace` at the placing onto RACE copies `0x42F9`-`0x42FC` of the faces' winning races (`NoKnockdowns`, not Playable, `ArmorRace` DefaultRace = every Dread Sovereign addon's primary race), FLST `ZFW_LB_Races 0x42FD`, never reuse (a save keeps each base on its copy); the rush and Erodan's step refuse a ragdoll (PO3 `GetActorKnockState`); next free `0x4314`; unverified**): faces + voice types from Traits templates, Dread Sovereign Elven Armor (Nexus 183403, installed as its own mod, worn by GetFormFromFile, never mastered or copied) + own weapons, one spell pack each (Malphas: Dark Hierophant, Ghostlight.esl cleaned via KittytailsPacksClean; **every spell at the player or an ally at 25% since 2026-11-20: hidden perk `0x42E2` Mod Spell Magnitude on all 8 NPC records, Tyr's Railbolt had nearly one-shot the curator from range; the slows exempt through KYWD `0x42E3`; the aura's resistances 60 magic / 40 elemental since 2026-11-28 (were 40 / 30); melee capped 2026-11-20: `LB_DAMAGE_MULT` 1.6 -> 1.0 (0.77 since 2026-11-28, under Enemy Threat's boss x1.3: total 1.0), own weapons 48-70 -> 28-34, a power attack <= ~200 before armor at Adept**), their fights in ZFW_LightbornScript (pillars, standards (Enderal's war-camp banner `CivilWarBanner02` since 2026-12-07: the farmhouse post read as a wave lantern; **the Nehrimese cloth `0EAC23` hung on its crossbar by `Raise` since 2026-12-08**: the frame alone is a bare post, as Prophecy's War Banner found), rewind, growths, sins, doubles, blasts; **2026-11-28: Tyr bends time - SPEL `0x42F6` on the player: -50 SpeedMult, -0.5 both hands' weapon speed, 3 s, every 40 s within 700 (4 s every 20 s until **2026-12-08, when every Lightborn slow was cut** - curator: Esara's slow made her unreachable as she leaps away - Esara's Chronal Drag -30% for 3 s every 45 s and never within 8 s of a leap (was -40% / 5 s / every 15 s), Irlanda's Binding Chains 2 s once per 20 s (was 3 s / 8 s); **Esara's Rupture Comet at half magnitude** (2026-12-08, curator: she spams it in a large area: our verbatim copy `ZFW_LB_RuptureComet 0x4314` at 120, the pack's 240 unlearned on a loaded save; its explosion covers 2100 units and it costs her no Magicka, so every cast lands; **Fog Wood masters `Supernova.esl`** since; unverified); **Saldrin buffed** (2026-12-08 night, curator: one more double every 10 s while fewer than 6 stand (dead ones leave the books: `CompactMinions`), and while any stands the player carries `ZFW_LB_AbDissection 0x4319`, whose script damages every resistance above zero (magic, fire, frost, shock, poison) to a quarter each second and restores it when the last double falls, at `Finish`, or on a tick outside the run; purple enchant sheen as the tell; unverified); **same night, the Lightborn batch**: every Lightborn stagger immune (hidden perk `ZFW_LB_NoStagger 0x431A` ModIncomingStagger x0 = no Chocolate Poise break + ability `0x431C` carrying Prophecy's `ZP_StaggerLockout`, which Prophecy's and EGO's Stagger effects refuse: **Fog Wood masters `Zenderal - Prophecy.esp`** since; Saldrin's doubles still stagger); Erodan swings x2 (`ERODAN_SPEED_MULT`, 2.8) and Last Rite carries our ENCH `0x431E` (fire 10, Absorb Health 20, bleed 15/s x 8 s `0x431D`, exempt from the temper via `ZFW_LB_Mechanic`); **no blessings** (never granted; `RemoveBlessings` strips old saves at run start/end and on load); **Malphas' Blight** `0x431F`-`0x4322` on the player while he stands (Mod Incoming Spell Magnitude x0.4 on effects with MagicRestoreHealth / MagicAlchFortifyHealth (Enderal's Life Potions) / MagicAlchRestoreHealth (Ambrosia too) via PerkToApply + HealRateMult -60; pure-script heals not reached); **pairs past wave 35**: every 5th wave two different gods (kinds 2p, 2p+1 mod 7: 40 Tyr + Esara...; `LightbornPairWave`, `SpawnLightborn(kind, abSecond)`, `LightbornRef2`, the second emerges after the first lands); Cure Disease Potion in the caches' pool; next free `0x4323`; all unverified); unverified); its in/out sounds were silent (SNDRs cast to `Sound`) until 2026-12-06: SOUN `ZFW_LB_TimeBendIn 0x4302` + `MAGCloakOut 03966B`, next free `0x4314`, unverified; the world and Tyr run on (a first `sgtm` build slowed Tyr too) - every style carries its own melee/magic/ranged/staff weights (`scores`; Tyr 3 : 1: he had spammed spells over the source's 1 : 1.5) and is relentless (`AGGRESSIVE`: Offensive 1.0, Defensive 0.15, no circling / fallback / dueling; Esara keeps her distance), every Lightborn swings at `LB_WEAPON_SPEED` 1.4**; **2026-11-28 afternoon: every god RUSHES (curator: "Rush forward like Whirlwind Sprint... Gods with inhuman speed and strength"; Whirlwind Sprint has no record left in Enderal's Skyrim.esm): every 8 s a melee god 300-1600 from its target crosses the ground in ~0.3 s (restrained `TranslateTo` at 4000 u/s, half-seen, `MAGShoutSprintFire` + gold shader + dust), lands 110 out by `MoveTo` on the target's bearing, staggers it (`ZFW_LB_RushShock 0x42F7`-`0x42F8`, Mechanic keyword) and power-attacks; Morala closes to 400, Esara leaps 700 away onto a lattice cell centre; **Morala's Spore Growths (2026-11-29 evening, curator: the 3rd Lightborn's healing too aggressive): one planting of 3 per quarter of her Health lost (75/50/25%), each gone at one hit or a touch ("Tear out"), 1%/s heal each while standing, each lit (LIGH `0x42FE` in her green + `tools/08`'s re-lit copy of the NQ07 Blackreach mushroom, `meshes\Zenderal\FogWood\SporeGrowth.nif` in Patch Collection); was one every 18 s, 6 hits, up to 4; **her AI's Boon VI + Flash Heal gone the same evening ("she just infinitely heals now": a mid-fight save loaded above 75%, so no planting by design, and her AI healed; generated `LightbornUnlearn` strips a save-loaded god); every Lightborn ability shows the large wave-style text (quest objectives 100+, `ABILITY_BANNERS` -> generated `AbilityBanner(key)` -> `ShowAbility`, 22 texts); **19:35: the 'still heals' was Save95's four stranded old-build growths (2%/s): a first-tick `AuditNodes` removes an older build's growths, new growths are planted round THE PLAYER (her rushes left them in the fog), `GROWTH_HEAL` 0.01 (0.5%/s each), Health + hit traces every tick; her gear has no enchantment (plugin parsed); **19:40 -> the curator's design: FOUR growths 150-260 round HER, a 10 s window then any standing growth feeds her 25% at once and the rest wither (`GrowthsFeed`), no per-tick heal; only hits with an actor behind them count (a hazard and our own burst had broken three growths at planting); `Raise` reuses freed node slots (the 8-slot array had filled: plantings 2-3 raised nothing); her own Spore Burst bolt (`0x42FF`-`0x4300`, the Myrad poison ball untempered, 35/s x 2 s, every 9 s); wood elementals (`11AAC6`, 2 every 25 s, max 4) - 'have her attack more and summon spriggans periodically'; 20:06 log: all of it ran (growths `3D TRUE`, one feed, two plantings torn out); ring widened to 280-420 +-25 degrees ("not all next to each other")**; **Irlanda's Wrath of the Heavens (Prophecy `0xA43`) out of her kit after the 20:36 render crash drawing its light-shaft scatter projectile `0xA4B` (`Lightpower\HolyBoltProj.nif`, Tyr's Chaos Furnace shape); Fireball stands in, unlearned on a loaded save; Malphas' Ordinance of Light likewise out 2026-12-05 (its dome explosion crashed Zen's stage 2)**; **the exit stone carries a beacon for the whole run (same evening): the manifest beam at 1.6x stood on it + LIGH `0x4301` warm white r2000, placed at the start and healed every tick, doomed at the end; quest property `WoodStone` = the placed stone `0x961`**; unverified**; the doubles never rush. And the seven are `ActorTypeBoss` with TrueHUD boss bars (`src/FogWood/data/SKSE/Plugins/TrueHUD/TrueHUD_ZenderalFogWood.ini`, shipped via the manifest: TrueHUD reads every ini in that folder, a keyword means nothing to it; the double has neither); Enemy Threat's boss perk (ticked) now halves their damage taken, 3x poise, 5 s stagger lockout and x1.3 dealt, so `LB_DAMAGE_MULT` 0.77 and the temper perk 0.192 keep the approved totals (1.0 / 0.25). Unverified**), a blessing each until the run ends, 56 lines for the curator to record (FogWoodLightbornLines.md). Unverified.** **Wave 5 (2026-11-20): two render-thread crashes at Tyr's first cast, both drawing particle systems while Elemental Mastery's Chaos Furnace (hazard-spawn explosion `000845:KittySpellPack02`, mesh `ElementalMasteryStormHazardSpawnExp.nif`) was in play; mechanism open (Community Shaders on both stacks); the spell is out of his kit, Enderal's `_54E_SpellChainLightning_NPC` stands in, and every `FB_*` fallback the gear block names is an FS record (`tools/07` wrote `Skyrim.esm`: none could resolve). Manifest FX now fade and are deleted on a later tick (`DoomRef`).** **Music (2026-11-21): MUSC `ZFW_LB_Music 0x42F2` = Enderal's "Prophet (Epic Battle Theme)" (`046F7A`, the NoCond copy: `0951F5` waits for combat and the god emerges out of it; the main quest's Combat_Epic track, otherwise unheard on 2.1) on the Lightborn waves, `BossMusic` on as the god manifests, off at its death / the run's end; `ZFW_LB_MusicWave 0x42F3` = FS's arena "Bloodthirst" (`043343`, an in-combat track) for the whole run (`RunMusic`), outranked by the boss type; unverified. **2026-12-07, the curator's own tracks**: MUST `ZFW_LB_WaveTrack 0x4303` (AuraSound "Hidden Place", the run, no IsInCombat condition: plays between waves too) and `ZFW_LB_BossTrack 0x4304` (Synthezx "Tension Bow", the Lightborn waves) on `Music\Zenderal\FogWood\*.xwm`, encoded by `tools/09` into Patch Collection (trim, level, soft clip, limiter -2.5 dBFS, xwmaencode 192 kbps; -13.1 / -11.9 dBFS loudest-quarter RMS), never committed; the two MUSC now cycle them; **same night: a theme per god** - MUST `ZFW_LB_Track_<god>` `0x4306–0x430B` + MUSC `ZFW_LB_Music_<god>` `0x430C–0x4311` for kinds 1-6 (Esara Unbroken Bow, Morala Arco Adagio, Irlanda Burning Strings, Saldrin Iron Arpeggio, Erodan Iron Storm, Malphas Broken Bow; Tyr keeps Tension Bow), FLST `ZFW_LB_MusicTypes 0x4312` read by FormID in `BossMusic(True, aiKind)` (`LightbornTheme`, `BossTheme` remembers which is on), the picks in `tools/07` `THEMES` (one line each); and `ZFW_LB_WaveTrack2 0x4305` (AuraSound "Bones") + `ZFW_LB_WaveTrack3 0x4313` (AuraSound "Hide and Seek") cycled with Hidden Place (lists in `tools/07`); `tools/09 --music-dir` encodes all ten; next free `0x4314`; unverified.**

- **Source:** `src/FogWood/` (generated from scratch by `tools/01-build-wood.py`; never hand-edit the generated YAML)
- **Ships:** `Zenderal - Fog Wood.esp` (**full plugin**, not ESL; HEDR 1.7; masters Skyrim.esm, Update.esm, FS and, since
  2026-11-06, `Zenderal - Goblins.esp` for the goblin waves) + 4 scripts
- **FormID block:** `0x800–0x337A` (see below)

> **Not ESL: the light flag left the wood with no ground.** **[observed in game 2026-11-05]** As an ESL plugin the
> worldspace loaded but none of its 25 new cells showed terrain: no floor, the player fell through
> (`player.getpos z` -1064 standing on the marker at 4520). The structure was correct (each LAND inside its own
> cell's temporary group). In the list, the two ESL plugins that add terrain (EVGAT_Enderal, Temple of Malphas -
> Neo Enderal) put it only into cells Skyrim.esm defines; Vyn Full Extend adds ~10,000 *new* cells with terrain as
> a **full** plugin and they work. So: new exterior cells with LAND go in a full plugin. Rebuilt without `Small`
> (135 full plugins in Ultra with it). **Whether the full plugin fixes it is unverified in game.**
- **Pillar:** modern combat (curator's design, 2026-11-05): a build-testing arena

## What it is

The Fog Wood is a separate small worldspace, `ZFW_FogWood 0x800` ("The Fog Wood"), where endless waves of
Enderal's own creatures come for the player. The curator's design:

- **Practice deaths.** Dying ends the run: the player drops into bleedout, is sent back to the entry stone and
  shown the wave reached.
- **Fixed ladder.** Waves climb through Enderal's creature levels (`_NNE_` EditorID prefix = level), the same for
  every build, so "wave 12" means the same thing for everyone.
- **No rewards.** No experience and no loot from arena enemies: infinite waves can't be farmed.
- **Entrance:** a stone in Enderal's own pine forest (the north Heartland, between the Tower Encampment and Castle
  Bleakstar; until 2026-11-06 deep in Whisperwood), a quiet spot away from quests and Enemy Density groups.

## Status (2026-11-07)

**Space verified, arena built and deployed, arena unverified.** The worldspace, its navmesh, weather, walls and markers
are verified in game (2026-11-05, after the coordinate fix below: a Vyn save loads, the player arrives on the ground
among the pines, spawned creatures move on the generated navmesh). The arena (quest, stones, waves, elites, bosses,
drops, practice death, no rewards) is built, compiled and deployed (as MO2 mod `Zenderal - Fog Wood` until
2026-11-06, now inside `Zenderal - Patch Collection`; ships from list 0.9.4),
and **partly verified**: the first tests (2026-11-05) confirmed the stone, the entry, waves spawning and the arena loop;
they found mixed-species infighting (fixed by spawning disabled), then two Arps of one faction fighting each other,
and the elemental hit-registration problem below. The themed-horde build of 2026-11-06 (one kind per wave, 20+,
more elites, werewolves, always chasing) still had spawns fighting each other in its first test: **members of one
faction are not allies unless the faction is Ally to itself** (postmortem below). Fixed the same night; the next
test still had it, and found that dying left the player on the floor and that the loot never showed: the alias
script had never bound (postmortem below), so bleedout had no listener. Alias binding, a bleedout fallback in
the loop, loot dropped on the ground and 40 spawn aliases that log spawn-on-spawn hits are in the build of
2026-11-06 00:53, deployed, **unverified**. The infighting's cause is still open: read `ZFW hit:` lines in the
Papyrus log after the next run.

**First tester report (Discord, 2026-11-07, on list 0.9.4's build):** (1) enemies, Lost Ones especially, lose
the player and stand around; (2) items dropped in the wood are gone for good, a warning would do; (3) wave 2
(werewolves) cleared and no wave 3 came; (4) one wave's Apothecarius ghosts and skeleton ghosts fought each
other. (1) and (4) are the curator's own findings of 2026-11-06, addressed in the builds after 0.9.4 (converge /
stuck / far relocation; the friendly-fire GMSTs). (2) and (3) got the 2026-11-07 build: the loop registers its
next tick FIRST (an error anywhere in `OnUpdate` used to end the loop and with it the waves), a wave's last
few are gathered to the player after 20 s without a kill, a spawn outside the walls is brought back, the
caches give back anything that is not the fog's stock, and the entry message warns that loot left lying is
swept. Nothing in the script deleted an item the player dropped until 2026-11-09 (the sweep took only the fog's
own drops, two waves on), so why the tester's items were gone is open: the sweep of unlooted drops is the likeliest
reading of "dropping items". All unverified in game.

**Co-op session, 2026-11-10 ("Fog wood isn't clearing up bodies"):** the curator ran two arena runs (00:56 and 01:06)
as host of a Skyrim Together session with three other players (GreaseBall, Yamato SenJi, Monk MAN; the host's
`tp_client.log` 00:48-01:11). The script's own path was sound (no error on any `Doom`/`Delete`, the loop ticked),
and the bodies still stood, for two co-op reasons found in the logs - postmortem below. Fixed on the Papyrus side
the same night (`SweepCorpses`; the EP fork's `receiveEP` gate in [`FeverDeathLatchFix.md`](FeverDeathLatchFix.md)),
deployed into Patch Collection 01:45, **unverified in game**; the Skyrim Together side (a deleted temporary actor
should be removed on the server, not handed on) is a separate task on the co-op fork.

**Waves that never came (curator, 2026-11-15):** several times the next wave did not spawn after the last visible
kill. The 2026-11-14 solo logs show it: wave 3 of the 22:42 run (24 spawns) had 23 corpses listed when the player
gave up six minutes later, one spawn alive and uncounted, no error and no relocation line (the trace budget was
spent). Two answers in the 01:00 build, deployed into Patch Collection: the stone in the wood now offers a way out of
a stuck wave during a run (`RunMsg`; *Call the next wave* until 2026-11-20, a gather to the stone since), and a stall
is handled and logged (`STALL_SECONDS`, `TraceSpawns`; both below). Why the spawn would not die is still open; the next stall's `ZFW left:` lines will say. Unverified in game.

**The Rogue (curator, 2026-11-15):** the entry stone in the pine forest is gone. A man called Rogue, in the Set of the
Tracker, sits on the fence base beside the Castle Bleakstar road sign in Dark Valley and takes the player in through
dialogue; the stone inside the wood is still the way out (section below). Built 13:17, deployed into Patch Collection,
**unverified in game**: the seat height and his facing are first guesses (`ROGUE_Z`, `ROGUE_ANGLE`; bump
`ROGUE_VERSION` after moving them, a save moves him on its next load).

**He was never there (2026-11-19, curator):** both `PlaceAtMe` calls placed him and the seat with `abInitiallyDisabled`
and nothing enabled either (the stone's placement had its `Enable()`; his was dropped), so from 2026-11-15 to 11-19 every
save carried an invisible Rogue and an unusable seat. Fixed the same day: both enabled (existing saves too, on their next
load), the seat moved to the wall's front edge (`ROGUE_VERSION` 2), the player's return spot lowered to the ground, and a
10 s idle tick that re-seats him and logs `ZFW: the Rogue at ...; sit state N (3 = sitting)` once per load when his cell
is in. Deployed into Patch Collection. **The log answered it the same evening (18:46):** `ZFW: the Rogue moved to
-79195.6, 43215.1, 1144.6 (version 2)` on load, then `ZFW: the Rogue at ...; sit state 3 (3 = sitting), 0.01 from the
seat, package _DefaultSitLinkedRef, disabled False/False, linked TRUE`: the AI does sit an actor in a chair marker with
no navmesh under it when he is moved onto it. Whether he *looks* right on the wall is the curator's call. **Voiced the same evening:** the curator recorded his first three lines
through Motion Array (MP3) and asked for *greeting and goodbyes, additional lore and lines for if a player has TGM*; he
now has 15 lines (`0x827`-`0x838`, bullets below). By the end of the evening the curator had recorded all 15 (MP3) and
reworded seven after recording (`who_1` became a 29 s monologue): the texts below are the final ones and every recording
is installed through `tools/03` with lip sync from those texts. Plugin and script redeployed into Patch Collection.
Unverified in game.
Next test: find the Fogbound Stone in the pine forest (`cow Vyn -18 8`, then `player.setpos x -72640` and
`player.setpos y 33856`) (`player.moveto <slot>000961` puts you
at the wood's exit stone instead; the Whisperwood stone is script-placed, so `prid` has no fixed ID), activate it,
survive a few waves, die on purpose, leave by the stone.

To visit: `cow ZFW_FogWood 0 0`, or `player.moveto <slot>000954` (the entry marker; slot = the plugin's two-digit
Mod Index in MO2, `86` in Ultra on 2026-11-05). To test pathing, spawn a creature and let it chase you:
`player.placeatme 0FE4B3 1` (wolf), `player.placeatme 046EDC 1` (Lost One).

### History of the space

1. **Whisperwood copy, ESL** (first build): a 3x3-cell patch of Whisperwood with SureAI's navmesh. Loaded with no
   ground: the player fell through (`getpos z` -1064). As an ESL, none of the new cells showed terrain. In the
   list, the two ESL plugins that add terrain (EVGAT_Enderal, Temple of Malphas - Neo Enderal) put it only into
   cells Skyrim.esm defines; Vyn Full Extend adds ~10,000 new cells with terrain as a **full** plugin and they
   work. **New exterior cells with LAND go in a full plugin.**
2. **Whisperwood copy, full plugin**: terrain loaded; the curator found the mushroom forest the wrong look.
3. **Vyn pine-forest copy** (cells -20..-18 / 8..10): the entry marker, picked by distance from object *centres*,
   landed inside a rock. The curator asked for a fresh area instead: flat woodland terrain, lots of trees, a
   large space, dense but easy to path through. Copying a Vyn patch is retired; its generator (navmesh copy with
   edge/door cutting, NAVI re-parenting) is in git history before this build.
4. **Fresh build, first version**: crashed every load of a Dark Valley save (`SkyrimSE.exe+1215C4B`, ID 91891, a
   null interface in a Lost One archer's `MovementControllerNPC`, nowhere near the wood). Cause: the generator wrote
   the navmesh parent cell as X, Y; **Spriggit's YAML holds it as Y, X** (NAVM `Coordinates` and NVMI
   `ParentWorldspaceCoord`; all 3,001 / 5,823 of SureAI's checked), so every off-diagonal navmesh was registered under
   the transposed cell. Fixed; the save loads and the wood works (verified 2026-11-05). On the way, a test build
   without the NAVI record crashed at boot inside `NavMeshInfoMap` init (`SkyrimSE.exe+04E0234`, ID 30780,
   `InitTESThread`): **every NAVM needs its NVMI entry.**

## How the wood is built (fresh, `tools/01`)

A `PATCH`x`PATCH` (6x6) cell arena, cells -3..2 on both axes (24,576 units square, the entry at the origin), with a
`RING` of 1 cell of scenery around it: 64 cells of terrain and trees, 36 of them navmeshed. Everything is generated:

- **Terrain:** a few long swells within about +-50 units (`height()`, quantised to the engine's 8-unit steps), so it
  reads as ground and not a plane; normals from the same function. Floor texture `LPineForest02DensityGrass
  010B5D` (pine needles + 2 dense grasses) as the base layer of all 4 quadrants, with blotches of `LFieldGrass02
  01342A` as an alpha layer from a noise field. The list's grass mods win on the GRAS records as usual.
- **Trees:** stand on the navmesh lattice's vertices. Big pines (Skyrim's `TreePineForest01/02/04`, Enderal's
  `_00E_ScotsPine01-03`) every 3 vertices (768 units), jittered +-1, never closer than `TREE_MIN_GAP` 2 vertices
  (512 units); small pines (`TreePineForest03/05`) on free vertices; a floor of pine shrubs, reach ferns, clover
  and vurt fern fields (no collision) anywhere. Nothing else with collision: no rocks, logs or ruins. Scales
  0.9-1.25 / 0.8-1.1, random rotation. Each sits on the terrain height **interpolated** at its spot (the first
  build took the nearest 128-unit vertex and the small plants floated on the 8-unit steps between vertices), trunks
  sunk 4 units, floor plants 6, plus each mesh's own lift above its origin (`base_lift`: vurt_fernfield's lowest
  point is 19 units up). 2,061 pines + 7,040 floor plants (seed `SEED`).
- **Navmesh:** one per patch cell, a 256-unit lattice (17x17 vertices on the terrain heights, 2 triangles per
  square, consistent diagonal). Every triangle touching a tree vertex is removed: a 6-triangle hole (radius 256)
  around each trunk, and with the 2-vertex minimum gap every lane between trees stays at least two triangles
  wide. Parent cell coordinates are written **Y, X** (NAVM and NVMI alike; see the history). Triangles the entry
  cannot reach (small pockets sealed in by tree holes, 130 of 11,622 in the first build) are dropped, so nothing
  spawns where it cannot walk out. Border edges link to the neighbouring cell's
  navmesh (shared edge found by world position; `EdgeLinks` + `EdgeLink_x_y` flag). Winding follows SureAI's
  (read from a reference navmesh at run time: +1). The navmesh grid (NVGD) is built like SureAI's: divisor 10,
  cells y-major, a triangle listed in every grid cell its bounding box overlaps (96% match against a reference
  navmesh, the rest being SureAI's tighter test). The NAVI override (`000802:FS`) holds only our 36 entries, each
  `MergedTo` its linked neighbours, `Unknown2` = Enderal's constant.
- **Weather `ZFW_FogWoodWeather 0x803`:** FS's `SkyrimFog_HerzlandNebel 048085` with every colour, image space
  (`ISSkyrimFogNIGHT 0C820E`), volumetric light and directional ambient set to its Night value (dark at any hour),
  fog from 0 to 2500 (night 0 to 2250), max 1. FS's copy references `Update.esm`, hence that master. Climate
  `ZFW_FogWoodClimate 0x802` = DefaultClimate with only this weather.
- **Worldspace:** no parent, SmallWorld + CannotFastTravel, default water at -30000 (none), music
  `_00E_Music_Atmosphere_DeadForest 097C29`.
- **Walls:** four invisible planes (`CollisionMarker 000021`, `PortalBox` 2 units thick) `WALL_INSET` 512 inside
  the patch edge; the ring's trees run on beyond them into the fog.
- **Markers** (persistent, `XMarkerHeading`): the entry `0x954` at the origin (3 lattice vertices around it kept
  free of trees) and 12 spawn markers `0x955`-`0x960` on a 2,300-unit ring, each on a walkable lattice vertex,
  facing the centre: the wave quest's spawn points.

## The arena (`tools/02-build-arena.py` + `Scripts/source/`)

- **Entrance:** the Fogbound Stone, ACTI `ZFW_FogStone 0x805` (Skyrim's Shadow Stone mesh from `Skyrim - Meshes0.bsa`,
  which the list ships), **placed by the quest script, not by a cell record**: `ZFW_ArenaQuest.EnsureStone` does
  `PlaceAtMe` on the Tower Encampment map marker `132F43` (a persistent Vyn ref) and moves the ref to
  (-72640, 33856, 642) in cell (-18, 8) of the north-Heartland pine forest (curator, 2026-11-06: the Fog Wood is a
  pine wood, so its door belongs in Enderal's; 369 units from the nearest placed ref, Castle Bleakstar's refs 4,283
  away, the nearest Goblins pack 1,343; `scratchpad/pine_spot.py` scored every navmesh vertex of cells -20..-18 /
  8..10). Until 2026-11-06 the stone stood in Whisperwood at (-83776, 16832, 4452), cell (-21, 4), anchored on the
  Grimlight Gallery marker; `STONE_VERSION` (script constant, now 3) moves a save's already placed stone to the
  new spot on the next load. **The spot and the anchor are `AutoReadOnly` constants in the script** (`STONE_X/Y/Z`,
  `STONE_ANCHOR_ID`, resolved with `GetFormFromFile`), not quest properties: property values live in the save, so
  the first move (version 2) ran against the saved Whisperwood coordinates and changed nothing. So the plugin edits no Vyn cell and nothing of EPPI's or Enemy Density's can revert
  it. A second ref of the
  same stone stands in the wood's persistent cell (`0x961`, 320 units north of the entry marker) as the way out; the
  script tells entrance from exit by the player's worldspace.
- **The run** (`ZFW_ArenaQuest`, quest `ZFW_Arena 0x804`, start-game-enabled, player alias `ZFW_PlayerAlias`): the
  stone shows `ZFW_EnterMsg 0x810`; on Enter the player leaves **`EPFaction 039DCE`** (Enderal's `_00E_EPOnDeath` pays
  kill EP only to a killer in it; the faction is used by nothing else but the Overstrain scripts' own kill credit),
  is made essential (`ActorBase.SetEssential`), fades to the entry marker, and the first wave comes 10 s later.
  A 1 s `OnUpdate` loop (real time, so timescale is irrelevant) counts the living; when the wave is dead the next
  comes 8 s later. The loop also ends the run if the player is found outside `ZFW_FogWood`.
- **Waves are themed hordes** (curator, 2026-11-05: "20+ skeletons", "waves should all be part of the same faction -
  skeleton wave, goblin wave etc"): each wave draws ONE theme from the tier for its number (`ZFW_Tier1-5
  0x807-0x80B` = waves 1-3 / 4-6 / 7-9 / 10-12 / 13+; a theme may sit in several tiers; the theme just fought is
  re-rolled once). A theme `ZFW_Theme_<X> 0x4000+5n` is a FormList the script reads by index: [0] regulars (one kind until
  2026-12-08, a region's mix since: see *Mixed themes* below; an entry that is itself a FormList is one weighted entry the
  script picks inside, `PickBase`),
  [1] elites, [2] bosses, [3] a MESG whose `Name` is shown ("Wave 4: 22 Fleshless Lost Ones, 2 elite."), [4] a
  GlobalVariable scaling the pack (`ZFW_PackFull/Most/Half/Third 0x813/0x816/0x814/0x815` = 1 / 0.7 / 0.5 / 0.35:
  trolls, bears, giants, Lost One lords come in smaller packs), [5] (optional, 2026-12-07) a GlobalVariable capping
  that theme's elites (`ZFW_EliteCapTwo 0x83D` = 2: The Restless Dead's Crystal Ghosts and Ice Storm monks, the Frostcliffs' Frost Crawlers). Pack size `20 + 2*(wave-1)`, cap `MAX_SPAWNS` 30 (the
  arrays hold 40; this many live actors with the list's physics, dismemberment and equipment-display plugins is
  untested), times the theme's scale, never under 6, spread over the 12 markers (shuffled; the second and third on a
  marker are offset up to 120 units). The 26 themes are the `THEMES` table in `tools/02` (below).
  `PlaceAtMe(base, 1, false, true)` on the marker = **spawned disabled** (a live `PlaceActorAtMe` spawn runs its own
  AI with its own factions at once, and in the first test two species next to each other were already fighting before
  `Prepare` reached them), then `Prepare`: all factions dropped for `ZFW_ArenaFaction 0x806` (enemy of PlayerFaction),
  which is **Ally to itself** (see the postmortem: that is what makes its members allies), `IgnoreFriendlyHits()`
  (allies' stray blows otherwise add up to a fight; called again after `Enable`, since a disabled actor may not
  take it), Aggression 1 / Confidence 4 / Assistance 0, and **for the run `iFriendHitCombatAllowed` /
  `iFriendHitNonCombatAllowed` are raised to 100,000** (`FriendlyFire`, `Game.SetGameSettingInt`, restored at the
  run's end and re-applied on load: the hit log of 2026-11-06 showed bandits turning on bandits after their own
  spell projectiles struck them), then
  `Enable` and `StartCombat(player)`. **Always chasing** (curator: "alert to the player no matter what"): every
  second a spawn whose combat state is not *fighting* (idle, searching) or whose target is not the player is
  `StopCombat`ed and `StartCombat(player)`ed again (`Refocus`), which hands it the player's current position, so the
  fog never loses them and nothing else is ever their target. That was not enough (curator, 2026-11-06: enemies
  stood in the distance doing nothing, the last one could not be found, the run never ended): **a spawn farther
  than 1,800 units from the player for 5 s, or one that has not moved for 8 s while out of reach, is moved to the
  cache or spawn marker nearest the player that is at least 500 away** (`WatchFar`, `WatchStuck`, `Relocate`,
  `MarkerNearPlayer`: a clear lattice vertex, so nothing lands in a tree) and restarted on them, logged (`ZFW:
  brought`). The player is bounded too: past 11,500 on either axis (the curator ran off the edge; the invisible
  walls did not hold) the loop puts them back at the entry.
- **Elites** (curator: "additional elites"): `1 + (wave-1)/3` per wave, up to 5, counted inside the pack, from the
  theme's own elite list - Lords of the Lost Ones (Enderal's lich: dragon-priest body) with every undead theme, Arp
  shamans with goblins, werewolves with wolves, Vatyr Leaders with vatyrs, the Frost Crawler with spiders, lions
  with the cats, Ice Bears with bears, the Conjured Guardian with skeletons. Named `Elite <name>` (SKSE
  `SetDisplayName`), 1.6x base Health, drop a potion.
- **Bosses** every 5th wave: one from the theme's boss list (Goblin Chieftain, Tomb Guardian, Werewolf Alpha, Vatyr
  Leader, Desert Spider Queen, Grotesque Lost One, Lord of the Lost Ones L55, Glacier Hound, Conjured Guardian...)
  named `<name> of the Fog`, 2.5x Health, leading half a pack plus the elites; drops 2 potions and 12 ammo.
  **No elementals among elites or bosses** until this is understood: in the first test most direct musket shots at
  an elite Ice Elemental did no damage (hit registration on that creature's mesh, not the arena; the list's ice
  elementals already carry mesh and physics fixes). Open. **No goblin shamans** either: a goblin shaman's lightning
  freeing a dead Havok body is an open crash (2026-10-26 minidump work).
- **Werewolves** (curator: "werewolves with wolves"): Enderal has no werewolf creature base - the NQ29 boss
  `_00E_NQ29_Boss_Arveldhiin 14DA48` is a human who transforms, as the Theriantrophist player does. `ZFW_Werewolf
  0x4100` (L30, +350 Health) and `ZFW_WerewolfAlpha 0x4101` (L45, +700, height 1.15, `EncClassWerewolfBoss`) are the
  Snow Wolf's record rewritten by `tools/02` onto Skyrim's `WerewolfBeastRace 0CDD84`, which Enderal's Skyrim.esm
  keeps whole: skin `SkinNakedWerewolfBeast`, `WerewolfBeastProject.hkx`, attack data with `werewolfKnockbackSpell`,
  `csWerewolf 0A199D`, `EncClassWerewolf 0A1993`, `CrWerewolfVoice 01F2E6`, `AbWerewolf 0A1A3E`. No scripts, no
  factions, no death item. (Pandora builds the list's werewolf behaviour: see the Pandora overwrite memory.)
- **Skeleton waves use only vanilla-race bases.** Lost Ones Revised re-races most of Enderal's Fleshless Lost Ones
  onto `mihailancientskeletons.esp`'s race `000800`, and two Enemy Density hordes crashed on exactly that race's
  weapon attach (`EnemyDensity.md`; Enemy Density refuses them). The Skeletons / Fleshless Host themes therefore
  use the 13 bases whose winning record keeps `SkeletonRace 0B7998` (`_05E_SkelettBogen`, `_20E_Skelett_Range1200/
  1500`, `_20E_Skelett_Aggressive`, the `_25E_Skelett*` FS variants, `_25E_SkelettGhost`); the Conjured Guardians
  theme was dropped for it. `tools/02` resolves each base's winning race through the list's creature overriders
  (EGO, UCR, Lost Ones Revised and its EGO patch) and prints a WARNING for any Mihail-race base; the build must print
  none.
- **No rewards, but ammo and potions, on the ground:** a dead spawn is locked against looting (`BlockActivation`;
  the first builds used `RemoveAllItems`, which also takes the worn armour off, so dismembered bandits lay naked -
  curator 2026-11-06, traced by the DF session), then its loot is added and at once dropped beside it (`DropObject`): nobody opens 20 corpses in a horde (curator, 2026-11-06:
  nothing but silver bullets was found). 70% of the time (always for elites and bosses) 4-8 (boss 12) of the
  ammo the player has equipped (Papyrus Extender's `GetEquippedAmmo`: bow, crossbow, musket) **and** the Flintlock
  Overhaul's bullet `0x800` whenever the player carries any pistol of its `ZP_FlintlockWeapons 0x802` list (both
  `GetFormFromFile`, so that plugin is not a master). Potions by wave tier (`PotionTier`: Cheap waves 1-4, Standard
  5-8, Quality 9-12, Exclusive 13+; `ZFW_HealthPotions 0x80D` = `02E-05E_Genesungstrank`, `ZFW_ManaPotions 0x817` =
  `02E-05E_Manatrank`; never `01E_Lebenstrank`, the Rancid one the first build used): a boss drops 2 health potions,
  an Ambrosia `0FEC69` and a mana potion; an elite a health potion, 50% an Ambrosia, 30% a mana potion; a regular
  10% a health potion. Corpses are deleted when the next wave spawns; dropped items that were not picked up are
  swept when the next wave comes and at the end of the run. **The ground is cleaned each wave** (curator,
  2026-11-09): corpses are doomed `CORPSE_WIPE_DELAY` (2 s) after the wave clears, and before the next wave spawns
  `ClearDrops` takes both drop generations and `SweepGround` deletes every loose weapon, armour piece, ammo stack
  and potion in the wood (Papyrus Extender `FindAllReferencesOfFormType` within `SWEEP_RADIUS` 24,000 of the
  player, loaded refs only): the weapons the dead dropped from their hands, severed limbs' gear, and anything the
  player set down, which the entry message warns of. Until then a drop survived one wave (`RotateDrops`, two
  generations of 128 refs).
- **Practice death:** the player is essential for the run, so 0 Health is bleedout; `ZFW_PlayerAlias.OnEnterBleedout`
  **and** the 1 s loop (`IsBleedingOut()` or Health <= 0: Enderal has no health regeneration, so an essential player
  never gets up on their own, as the first death showed) end the run: spawns, corpses and drops deleted,
  Health/Magicka/Stamina restored (`RestoreActorValue` in bleedout stands the player up, as SureAI's Well of Life
  `_00E_A2_WellOfLifeScript` does), the player back beside the Whisperwood stone, EPFaction and essential state
  restored, a message box with the wave reached and the best (`ZFW_BestWave 0x80E`; `ZFW_CurrentWave 0x80F` is 0
  outside a run). The exit stone (`ZFW_LeaveMsg 0x811`) ends it the same way. Console escape from a stuck run:
  `cqf ZFW_Arena EndRun true`.
- **Wave banners are quest objectives** (curator, 2026-11-06: "large in the centre screen like the quest text"):
  the quest (`Type: Misc`) carries 55 objectives, shown with `SetObjectiveDisplayed(id, true, true)` and hidden
  again when the next shows (`ShowBanner`, `HideBanner` at the run's end), so the journal never piles them up. Text
  replacement fills them: `OBJ_WAVE0 + theme index` = "Wave <Global=ZFW_CurrentWave>: <Global=ZFW_WaveSize> <theme
  name>", `OBJ_BOSS0 + index` = "...: <Alias=ZFW_Spawn01> leads ..." (the boss always fills alias 1), 1 = cleared,
  2 = start, 3 = new caches. The theme index comes from `ZFW_Themes 0x818` (every theme in `tools/02` order);
  `ZFW_CurrentWave`, `ZFW_BestWave` and `ZFW_WaveSize 0x819` are GlobalShorts so the replacement prints whole
  numbers. **The three globals are the quest's `TextDisplayGlobals` (QTGL)** and `ShowBanner` calls
  `UpdateCurrentInstanceGlobal` on them first: a quest instance captures the globals QTGL names when the quest
  STARTS and the tags read that snapshot, which the call refreshes (every SureAI quest with such tags lists them,
  MQ04 `0A5820`/`0A581F`, and 37 scripts refresh). Without QTGL the tag is never replaced, and an unreplaced tag
  reaches the HUD's Scaleform text field as markup, which swallows it and the rest of the line: two tests read
  "Wave ..." (curator, 2026-11-06). Because the capture happens at quest start, a save whose quest started
  earlier needs the quest restarted once: **`ZFW_StoneScript` (outside the quest) stops and starts it** when
  `ZFW_QuestVersion 0x81C` is below the script's `QUEST_VERSION`, after the quest stored its placed stone in
  `ZFW_Persist 0x81D` (`PrepareRestart`; `EnsureStone` takes it back). The restart also re-reads every script
  property from the plugin. Bump `QUEST_VERSION` whenever the quest record gains objectives, globals or
  properties an old save must see.
- **Fogbound Caches** (curator, 2026-11-06): `ZFW_Chest 0x81A` (Skyrim's `ChestSmall02EMPTY` record, Chest01.nif,
  renamed) placed by the script: 6 at the start of a run and 3 more after every boss wave (array of 32), each on
  one of 40 **cache markers** `0x962`-`0x989` that `tools/01` puts on walkable lattice vertices with no tree within
  a vertex, none within 2 of a spawn marker, at least 2 apart (512 units), outside the entry clearing and **within
  2,700 units of the entry** (the first set was spread over the whole 6x6 wood, and in 2,500 units of fog the
  curator never saw one; the log showed them placed); a marker is used once per run, and each placement is
  logged (`ZFW: cache N at x, y, z`). The first build snapped random spots onto the navmesh with Papyrus Extender's
  `MoveToNearestNavmeshLocation`, which picks the nearest navmesh **vertex**, and `build_navmeshes` keeps every
  tree's vertex (only its triangles are cut), so a chest stood inside a trunk (curator, 2026-11-06).
  Stock by wave tier: 1-2 health potions, 60% a mana potion, 40% a stamina potion, 40% an Ambrosia, 1-2 from
  `ZFW_CachePotions 0x81B` = every Protection potion Enderal ships (Fire Cheap/Exclusive, Frost Cheap, Shock
  Cheap/Enhanced, Magic: only the Rancid `01E_Magieschutz 014E2C` exists) **and, since 2026-12-08 night, the Cure Disease
  Potion `_00E_Krankheiltsheiltrank 0672D6` (curator: "put cure disease potions in the loot pool for the supply crates"; one
  pick in seven)**. Deleted at the run's end, **after the
  stock is taken back out and whatever else is in them (the player's deposits) goes to the player**
  (`ClearChests` / `RemoveStock`; a tester lost items left in the wood, 2026-11-07).
- **Spawn aliases:** `ZFW_Spawn01-40` (alias IDs 1-40, Optional), filled with `ForceRefTo` as each spawn is placed and
  cleared at its death; their script `ZFW_SpawnAlias` forwards every `OnHit` from a non-player aggressor to
  `ZFW_ArenaQuest.SpawnHit`, which logs aggressor, victim, source, projectile, factions, the aggressor's combat
  target and the victim's hostility (`ZFW hit:` lines; `ZFW target:` lines from `Refocus`), `TRACE_BUDGET` 120 lines
  a run. That is the evidence for the open infighting question.
- **No console, no god mode** (curator, 2026-11-06): the stone refuses a run while god mode is on (Papyrus
  Extender `GetGodMode`), the loop ends a run the moment it turns on, and the quest registers for the `Console`
  menu during a run (SKSE `RegisterForMenu`): opening it ends the run, with the reason in the end message. Papyrus
  cannot disable the console itself; ending the run is the deterrent, and every command, `tgm` included, needs
  the menu open.
- **Every game load** (`OnPlayerLoadGame`) re-checks the stone and restarts the loop if a run was in progress.
- **The loop cannot die of an error** (2026-11-07): `OnUpdate` calls `RegisterForSingleUpdate` before any work.
  It used to register at the end, so one aborting error (a fatal cast, a stack dump) anywhere in the tick ended
  the loop for the rest of the run: no deaths processed, no next wave. A tester's wave 3 never came after wave 2's
  werewolves (2026-11-07); whether this or a lost werewolf was the cause is unknown, both are covered now.
  **Postmortem (2026-11-09): registering first made the tick reentrant.** Papyrus runs every event on its own
  thread, so the tick that arrived a second later ran while `SpawnWave` was still placing its 20-30 actors (a
  `PlaceAtMe` per actor, several seconds), saw `WaveActive` still false and the wave time passed, and spawned a
  second theme on top of the first (the curator: "multiple factions spawn in at the same time"); concurrent
  `ProcessDeaths` would also have paid a death's drops twice. The tick body is `Tick()` now, run under an `InTick`
  flag: a tick that finds the flag up returns, unless the flag is older than `TICK_TIMEOUT` (30 s), which means
  the earlier tick died of an error and never cleared it. `SpawnWave` also stops placing when the run ended under
  it (a bleedout from the alias, the console). The registration-first build shipped only in Patch Collection,
  not in a list release.
- **Every spawn alias carries a package** (`PackageData` = `_DefaultSandboxEditorLocation512 01B217`, 2026-11-09).
  The Vagrant `_10E_Bandit05_Range2500 02F48C` stood in combat, target set, never moving, every time she spawned
  (curator, 2026-11-09). She is the one base of the 145 in `THEMES` whose own package overrides combat: no
  `AIPackages` template flag (the working `_10E_Bandit09_Range2500 02F44A` has it), own package
  `_DefaultSitLinkedRef 0DD723`, whose **`InterruptOverride: Combat`** makes the package run *instead of* the
  combat behaviour, and a `PlaceAtMe` copy has no linked chair to sit on (Enderal places her with a linked ref at
  the Eisbrecherwarte). An alias package outranks an actor's own list, so every spawn now runs a plain sandbox out
  of combat and the engine's combat behaviour in it; `tools/02` prints the bases with such packages
  (`combat_override_packages`). The stuck Vagrant in the 12:25 log was the ranged `02F442` (crossbow, 15 bolts:
  an archer holding position), a different base. Unverified in game.
- **The last few are gathered** (2026-11-07): with `LAST_FEW` (3) or fewer alive and no kill for `NO_KILL_SECONDS`
  (20), every live spawn farther than `NO_KILL_RANGE` (600) is `Relocate`d to the clear marker nearest the
  player (`GatherLastFew`, `ZFW: gathering` lines); nearer ones are left alone, so a long boss fight is not
  mistaken for a lost enemy. A live spawn outside the walls (`Outside`, the player's `BOUND` check) is brought
  back at once: a ragdoll can leave through the edge wall, and the player cannot follow.
- **Bodies are disabled now and deleted a tick later** (the DF session, 2026-11-07): `ClearCorpses` /
  `ClearSpawns` `Doom()` a body (disable it and queue it) and `DeleteDoomed()` runs on the next 1 s tick and at
  the end of `EndRun`, so no body is disabled and deleted in one frame and none in the tick that spawns the next
  wave: a player's crash (2026-11-07) freed an arena skeleton's 3D while IED's weapon re-hang job for it was still
  queued (the `0FDDB2D` chain; postmortem in [`EnemyDensity.md`](EnemyDensity.md)).
- **Every dead arena actor in the wood is swept, listed or not** (`SweepCorpses`, from `ClearCorpses`, 2026-11-10):
  Papyrus Extender `FindAllReferencesOfFormType(PlayerRef, 43, SWEEP_RADIUS)` (NPC_ bases = every actor), then
  dead + in `ZFW_ArenaFaction` + in the wood + not the player → `Doom`. It catches the corpses Skyrim Together sends
  back (postmortem below; spawned characters get their factions back, so the faction test finds them) and any
  body the 80-slot list never held. Companions, summons and remote players are not in the faction. `ClearCorpses`
  now traces once per call outside the budget (`ZFW: doomed N listed corpses, swept M other dead arena actors`),
  and the wave clear traces `ZFW: wave N cleared, K corpses listed`: the 2026-11-10 log could not say whether the
  wipe had run because the `ZFW target:`/`ZFW hit:` lines had spent `TRACE_BUDGET` in the first wave.
- **The stone gathers what is left** (`ZFW_RunMsg 0x81E`; 2026-11-15 as *Call the next wave*, which wiped whatever
  still stood and spawned the next wave without caches; **since 2026-11-20 a gather**, curator: the stone must never
  clear a wave, only bring the leftovers so the wave ends by the player's hand): activated during a run it asks *Call
  them to the stone / Leave the Fog Wood / Stay*. The call only raises `GatherAsked` + `GatherStone`; the loop acts
  on them at the top of its next tick (never beside `SpawnWave` or `ProcessDeaths`): `GatherAll` sets every living
  spawn, then every living Lightborn minion (`ZFW_LightbornScript.GatherMinions`; nodes stay), on a ring round the
  stone with `MoveTo(stone, r cos, r sin, GATHER_DROP)` and restarts them on the player: the first `GATHER_INNER` (12)
  at `GATHER_RING` 320, the rest at `GATHER_RING_OUTER` 440, 64 above the stone's height so rolling ground is
  landed on. No cache marker is used: the nearest lies 749 units from the stone, the next ~1,000; instead the ring
  relies on tools/01's `ENTRY_CLEAR` (no trunk on a lattice vertex within 3 vertices = 768 units of the entry, and
  the stone stands 320 north of it, so an outer-ring point reaches y 760 at most). Nothing is killed, the stall clock
  `LastGatherAt` restarts, `TraceSpawns("gathered")` logs the leftovers. Called between waves it still brings the
  next wave after `FORCED_WAVE_DELAY` (3 s). `QUEST_VERSION` stays 3 (no new property; the new script variables
  default on old saves). Unverified in game.
- **Stalls are escalated and logged** (2026-11-15): the 20 s gather (`NO_KILL_SECONDS`) now runs on its own clock
  (`LastGatherAt`; it used to reset `LastKillAt`, so "no kill for N seconds" could never grow past 20). With
  `LAST_FEW` or fewer alive and no kill for `STALL_SECONDS` (60), `GatherLastFew` also brings every remaining
  spawn that has no line of sight to the player (`HasLOS`, valid with the player as target: under the ground,
  behind a wall; a boss in plain sight keeps its fight) and `KillEssential`s one bleeding out at 0 Health (no theme
  base is Essential or Protected - 131 scanned on 2026-11-15 - so this is a net, not a fix). The first three gathers
  of a wave and every stone gather log each remaining spawn outside the budget (`TraceSpawns`: dead, Health,
  bleedout, 3D, disabled, distance, Z against the player's, LOS, combat state and target, AI, worldspace).

## Postmortem: the alias script never bound (2026-11-06)

The first death left the player lying in the fog: no bleedout handler ran. The Papyrus log had it from the start:
`Unable to bind script ZFW_PlayerAlias to <nullptr alias> (0) on <nullptr quest> (00000000) because their base
types do not match`. In the quest's VMAD, each alias script binding is a `Property` whose **`Object` is the quest
itself** and whose `Alias` is the alias ID; `tools/02` wrote `Alias: 0` with no `Object:` (every SureAI quest has
`Object: <the quest>`, e.g. `Abilities 0EEE9B`), so the VM had a null quest and bound nothing. Everything on the
alias was dead: `OnEnterBleedout` (practice death) and `OnPlayerLoadGame` (array growth, stone re-check). Fixed in
the generator (`alias_binding`), and the quest loop now also ends the run on `IsBleedingOut()`. Recorded in
`arch-docs/workspace/spriggit.md`. Lesson: a quest script that never reports anything on an alias is not "quiet",
grep the Papyrus log for `Unable to bind` after every first launch.

**Second half (01:03 launch):** with the alias bound, `OnGameLoaded` died on its first line, `Error: Cannot cast
from None to Actor[]`: `If Spawned == None` is a **fatal** Papyrus error for an array (the VM cannot cast None to an
array type) and aborts the function, so the stone move it was about to do never ran (curator: "it doesn't look like
you actually moved the stone"). Arrays are tested as booleans: `If !Spawned` (false for a None array and for an
empty one). Same fix in `StartRun`. Recorded in `arch-docs/workspace/papyrus.md`.

## Postmortem: same faction is not the same side (2026-11-06)

Three builds in a row had spawns fighting each other, and three fixes in a row were guesses that treated the
symptom: spawning them disabled so no AI ran before `Prepare`, Assistance 0, `IgnoreFriendlyHits`. The third test
(one kind per wave, so species had nothing to do with it) still showed it. The cause is a faction fact read from
Enderal's own data: **the engine does not treat two members of one faction as allies.** A faction's members are
allies only when the faction carries an interfaction relation **to itself**. 102 of Enderal's 339 factions declare
exactly that (`Reaction: Ally`, target = own FormKey): `UndeadFaction 005104`, `AnimalFaction 046E73`, and
`Creature_WolfFaction 103D94`, whose *only* relation is to itself (that is what makes a wolf pack a pack). The
arena faction declared only `PlayerFaction: Enemy`, so every spawn was **neutral** to every other, and a neutral
hit by a stray swing or an area spell is being attacked, which `IgnoreFriendlyHits` does not cover (it is for
*friendly* hits). Fix: `ZFW_ArenaFaction` is `Ally` to itself (`tools/02`). `Refocus` now also writes a line to
the Papyrus log whenever a spawn's combat target is not the player (both names, `IsHostileToActor` both ways,
faction membership, relationship rank), so a recurrence is read, not guessed. Lesson, kept in
`arch-docs/enderal-record-patterns.md`: a new faction whose members must not fight needs itself in its
relations.

**It recurred with the self-Ally faction** (test of 00:31): `ZFW target:` lines show Fleshless Lost Hunters (the
skeleton archers) targeting each other, `hostile TRUE/False` (one way: the attacker holds the victim as a target,
the victim does not yet), both in the arena faction, relationship 0. Those bases share only `UndeadFaction`
(itself Ally to itself), so faction relations are ruled out. Archers in a ring around the player shoot through
each other, so friendly fire from arrows is the suspect, which would mean `IgnoreFriendlyHits` does not cover
NPC-on-NPC hits the way it covers the player's. **Open**: the spawn aliases now log every spawn-on-spawn hit
with its source and the victim's hostility before and after; the next run's `ZFW hit:` lines decide it. If arrows
are the cause, the fix is to make the spawns unable to hit each other (a perk on each spawn with `Mod Attack
Damage` x0 against the arena faction does not stop the hit event; a cleaner route is a dedicated combat style
or spacing the archers so the ring does not fire through itself).

## The Rogue at the signpost (2026-11-15) - Dakeyras since 2026-11-19

**"Dakeyras the Fogwalker" (2026-11-28).** The curator wanted his name to tell players he is the guide to the Fog
Wood. Enderal titles its role NPCs "Name the Role" or "Role of the Place" (Arveldhiin the Wanderer, Belend the Master
Brewer, Belosh the Searcher, Burned Keeper, Chronicler of the Ishyian); from options in those shapes (the Fog Warden,
Guide of the Fog Wood, the Fogbound, a role-only "Fog Wood Guide") he picked the Fogwalker, a nod to Enderal's own
"Nebelschreiter" (fog strider) theme. The display name is the one `Value:` line `tools/02` writes onto his record;
his hair record keeps its editor name and none of his recorded lines speak his name, so nothing else moves. An
existing save shows it too: an actor's name comes from its base record at load. Unverified in game.

The curator wanted a person instead of the Vyn stone: *a male Rogue wearing the Tracker armor, sat on a wall somewhere
in Dark Valley, that you speak to*. Dark Valley is region `Jonas 0023A3` (123 Vyn cells; the Old Watermill, Bone Farm,
Castle Bleakstar, the Alchemist's camp). Its only low walls are Whiterun-kit farm-fence bases (`WRFenceBase*`, 75 units
high) in a few roadside stubs; the one a traveller passes is the fence base `032FEA` (`WRFenceBaseEnd01`, at
(-79220.68, 43170.23, 1101.59), yaw 0.744 rad) 42 units from the Fahlstern road sign `0297A5`/`0297A6` (FS; Fahlstern =
Castle Bleakstar) in cell `WaldTuerme 001D6C`. EPPI Improved Locations overrides that cell with one far object; nothing
moves the fence or the sign; a Goblins pack stands 1,450-1,740 units east of the seat.

- **Records** (`tools/02`, `0x81F`-`0x826`): NPC `ZFW_Rogue 0x81F` = `_03E_BanditSunCoastDamCamp 02F435`'s record (FS,
  Traits-templated on the male Highwayman face `02A1BA`, so it needs no facegen of ours) made ours: Essential + Unique,
  level 10, `TemplateFlags: Traits` only, no factions, no scripts, no items, Unaggressive / Cowardly / HelpsNobody,
  class `CombatRogue 013180`, outfit `ZFW_RogueOutfit 0x820` = the Set of the Tracker (`_25E_LSet_Pathfinders*`
  cuirass `0508C6`, boots `0508C4`, gauntlets `0508C8`, hood `0508CB`; the set bonus item is not worn), packages
  `_DefaultSitLinkedRef 0DD723` then a sandbox. Two top-level player branches (`Category: Player`, `TopLevel`) on the
  arena quest: *Take me to the Fog Wood.* (`0x821`-`0x823`; the response carries the TopicInfo fragment
  `ZFW_RogueTake`, run **OnEnd** so his line finishes, → `ZFW_ArenaQuest.RogueTake` → god-mode check → `StartRun`) and
  *What is the Fog Wood?* (`0x824`-`0x826`, two lines). Every response is conditioned `GetIsID ZFW_Rogue`. Topics are
  folders (`DialogTopics/<EditorID> - <FormKey>/RecordData.yaml` + `Responses/`), the shape of
  `ArkGenericDialogue_Museum1_0 028EA4`; `topicinfo.psc` for the fragment is in `papyrus-source/vanilla-stubs`.
- **Placement by script, no Vyn cell edited** (as the stone was): `EnsureRogue` reads the NPC base, the furniture
  `InvisibleChairMarker 06411B` and the anchor (Alchemist's Abandoned Camp map marker `053B65`, a persistent Vyn ref
  5,400 units away) **by FormID with `GetFormFromFile`, not through properties**: a quest's properties are captured at
  its start and the stone that used to trigger the one-time restart is gone, so an existing save gets him on its next
  load with no restart. It places the seat at `ROGUE_X/Y/Z/ANGLE`, places him, links the seat to him (Papyrus
  Extender `SetLinkedRef`, which `_DefaultSitLinkedRef` sits him in), moves him onto it and `EvaluatePackage`s; both
  are persistent and kept in `ZFW_Persist` across a quest restart (an actor = the Rogue, the furniture = the seat,
  anything else = an old stone). Every load and idle tick it puts him back on the seat if he is more than 200 units
  from it and not fighting, and `RetireStone` deletes the Vyn stone of a save from before. `ReturnToRogue` (run end,
  console exit) drops the player 160 units in front of him, facing him, 17 above the road there (ground 1082; the
  first build's `ROGUE_Z - 20` dropped him 42 units). The seat, in the fence base's own frame: (-12, 50, 75) = world
  (-79195.6, 43215.1, 1176.6), 12 toward the road so the hips sit at the front edge and the lower legs hang in front
  of the stone (the wall is 64 thick), 50 along it (47 from the sign board at its near end); the chair marker's root
  is the sitter's feet, so it sits 32 lower (`ROGUE_Z` 1144.6) and faces the wall's left normal (yaw - 90° = -47.4°),
  where the sign and the road are. The ground round the wall is 1068-1073 (the cell's LAND), so the wall top is 106
  up and his feet hang 72 above the road. Whether the AI sits him in a seat with no navmesh under it is the open
  question: the idle tick (`IDLE_TICK` 10 s) logs `ZFW: the Rogue at ...; sit state N (3 = sitting), <distance> from
  the seat, package ...` once per load when his 3D is in; the fallback is to move the seat down to the ground in
  front of the wall.
- **Postmortem, the disabled Rogue (2026-11-19):** `PlaceAtMe(form, 1, True, True)` places *disabled* (the fourth
  argument) so the position can be set before anything shows; the stone's placement followed it with `Enable()`, the
  Rogue's and the seat's did not, and no log says so (a disabled actor raises nothing). Four days of "unverified" were
  really "not there"; the curator noticed. `EnsureRogue` now enables both whenever either is disabled, so the saves
  from those days heal on their next load. Rule: after a `PlaceAtMe` whose fourth argument is true, the `Enable()`
  goes on the next line.
- **More of him (2026-11-19, curator: greetings, goodbyes, lore, god mode):** three more top-level player topics
  (`tools/02` `ROGUE_LORE`, branch / topic / INFO each): *Who are you?* `0x830`-`0x832` (*Me? A Hunter of sorts, tracked my prey a
  little too far into the Fog... it was only then... I realised... I wasn't the one hunting... The Fog it's unnatural...
  it changed me... Now I listen... Fog shifts, it beckons... I just point the way to those worthy of it... safer that
  way I suppose... The woods are my home now, never much liked stone walls and people anyway.* / *It's not me you
  should concern yourself with, I can take you to that which you seek.*), *What walks in the fog?* `0x833`-`0x835`
  (*Everything Vyn has to offer with teeth or a blade. Lost Ones, Arps, goblins, wolves, men. Worse, deeper in.* /
  *They come in waves, each thicker than the last. If you fall, the fog spits you out. I don't know what magic rests
  within it, but my guess is... it gauges strength... awaiting a worthy challenger... Why else would it manifest such
  entities within it, beckoning those with strength to tread deeper into its fog...*), *Is there anything to gain in
  there?* `0x836`-`0x838` (*Practice. The fog takes its
  dead back, so there's no loot worth the name and nothing to remember them by.* / *There are caches, if you look.
  Potions, mostly. The fog is generous with those, and with nothing else.*). Hellos `ZFW_RogueHello 0x828` and
  goodbyes `ZFW_RogueBye 0x82C` are Misc topics on the quest (`ArkGenericDialogue_Hellos 132D46`'s shape: Category
  Misc, Subtype Hello/Goodbye, no branch), one INFO per line flagged Random (+ RandomEnd on the last) so he varies
  them: *The mist's creeping in... what do you want?* / *The fog's still there... It always is.* / *The Fog's thick
  tonight...* (`0x829`-`0x82B`); *Mind the fog.* / *Don't get lost in the woods now...* (`0x82D`-`0x82E`). The curator
  reworded hello_1, hello_3, bye_2, who_1, who_2 and walks_2 (and hello_2's pause) after recording; my first drafts
  are in the git history. Only punctuation was normalised (dot runs to three, apostrophes, a capital after `?`). **God mode:** no condition function reads it, so GLOB `ZFW_GodMode 0x827` is set by the script
  (`UpdateGodMode`, PO3 `GetGodMode`) when the dialogue menu opens (`RegisterForMenu("Dialogue Menu")`; an INFO's
  conditions run when the player picks the topic, a few frames later) and each idle tick; *Take me to the Fog Wood.*
  then answers with `ZFW_RogueTakeRefuseInfo 0x82F` (*No. The fog wants something it can take. Come back when you can
  bleed.*, `GetGlobalValue == 1`, no fragment, so no run) instead of the normal line (now `== 0`); `RogueTake` keeps its
  message box for a stale global. Every INFO still carries `GetIsID ZFW_Rogue`. Round-tripped through Spriggit: 11
  INFOs, 15 lines, flags and conditions identical.
- **Voice (2026-11-19):** `tools/03-install-rogue-voice.py --lines` prints the 15 lines with the file names they become;
  `--src <folder>` turns `<name>.wav` or `<name>.mp3` (`take_1`, `tgm_1`, `what_1/2`, `who_1/2`, `walks_1/2`, `gain_1/2`,
  `hello_1/2/3`, `bye_1/2`; MP3 through imageio-ffmpeg's bundled ffmpeg, the only decoder on this machine) into
  `Sound\Voice\Zenderal - Fog Wood.esp\VT_Male_Bandit01\zfw_arena_zfw_rogue<topic cut to 16>_000008xx_<n>.fuz` in
  Patch Collection, through the Creation Kit's LipGenerator / xwmaencode / LIPFuzer with the records' own text
  (`--silent` = silent placeholders of the reading time, so an unrecorded line's subtitle still stays up). The naming
  rule and the recipe: [`workspace/voice-files.md`](../workspace/voice-files.md). Installed 2026-11-19: the curator's
  Motion Array recordings of all 15 lines (kept under their line names in `E:/Zenderal-backups/2026-11-19-rogue-voice`,
  not committed; the lip sync inside them is 7-37 KB of phonemes, a test tone's was 75 bytes). When a recording's wording differs from the INFO text,
  change the text and rerun: the lip sync is generated from it. Finding the reworded ones without the author's text:
  Windows' offline `System.Speech` dictation (`SpeechRecognitionEngine`, `SetInputToWaveFile` on a 16 kHz mono WAV)
  is rough but enough to tell a changed line from an unchanged one; its `Recognize()` repeats the result until the
  stream ends and then throws, so dedupe and catch.
- **Dakeyras (curator, 2026-11-19 evening):** *change his appearance to my preset "Zen's Joseph Goatee"*, *rename
  him to: Dakeyras*, *remove the tracker helmet / mask too*, and *make him sit on this rock* (a screenshot of a boulder
  by the hay cart 540 units south-west of the sign). The record (`tools/02` `DAKEYRAS_*`): Name Dakeyras; the Traits
  template on the Highwayman face dropped; race Half Qyranian `013748` (the preset's face part is High Poly Head's
  `00KLH_MaleHeadRedguard 000805`); the seven head parts, 18 NAM9 morphs, NAMA presets 9/1/15, skin-tone tint
  (`#615349`, race tint index 1, also QNAM), weight 75 and head texture `SkinHeadMaleRedGuard20 05164B` read from the
  `.jslot` in `overwrite/SKSE/Plugins/CharGen/Presets/` (a RaceMenu `formIdentifier` of an ESL carries the index
  bits: *Beards of Power.esp|032974* is `000974`); a hair-colour record of his own, `ZFW_DakeyrasHair 0x839`
  (`#1A1C1C`). The plugin masters `High Poly Head.esm`, `Beards of Power.esp` and `Brows.esp` since (Brows.esp will
  not serialize in Spriggit 0.40 - its one brow record was read from the binary). Outfit `0x820` without the hood.
  **The face itself comes from RaceMenu at runtime** (the curator: *you have the facedata, get it applied however you
  can*): `ApplyDakeyrasFace` calls `CharGen.LoadCharacterPresetEx(him, "Zen's Joseph Goatee", ZFW_DakeyrasHair, -1)`
  once per `DAKEYRAS_FACE_VERSION` while his 3D is loaded (idle tick), which puts the `.jslot`'s head parts, every
  slider including the six RaceMenu-only ones, and tints on him and rebuilds his head; the preset file ships in Patch
  Collection under `SKSE/Plugins/CharGen/Presets/` (not committed). `chargen.psc` warns *DO NOT USE ON NPCs* because
  it changes the actor base for good; he is unique and that is wanted. The open risk is the tint (a dark face) if
  RaceMenu does not generate one for an NPC without facegen files: the log line `ZFW: Dakeyras takes the preset`
  says whether the call succeeded, the in-game look says the rest. Fallbacks, both needing baked files: RaceMenu's
  Export Head with the preset on the player (the curator's character, Gunslinger, is a female Breton, so not as
  is), or `cqf ZFW_Arena DakeyrasFace 2` (`CharGen.ExportHead`, same thing, into `SKSE/Plugins/CharGen/`), then
  `tools/04-install-dakeyras-face.py --export <name>` copies `<name>.nif` + `.dds` to `FaceGeom`/`FaceTint\Zenderal -
  Fog Wood.esp\0000081F.*` in Patch Collection; a Creation Kit bake would drop the six RaceMenu-only sliders, and
  the list's CK (CKPE 0.4, CK 1.5.73, Root Builder) exits within ten seconds of launch anyway (2026-11-19, from
  MO2's Run button and from `moshortcut://`; no CKPE log written), cause not looked into. **The boulder** (confirmed by the curator: the one their last save stood on): `RockL05 0548FA` at
  (-80154.4, 42882.8, 1152.1), yaw 314.2, crown 1338, 300 across, beside the hay cart `12DABB` on the road 540 units
  south-west of the sign. `ROGUE_VERSION` 3: the seat at (-80026.4, 42826.2, 1271.0) facing 105 (the road and the
  cart) = the crown's eastern edge on the list's winning mesh (PG Patcher's copy of ERM's RockL05), computed by
  `scratchpad/rock_seat.py` the wall's way: hips 12 units inside the point where the surface falls 40, chair-marker
  root 32 below the surface (1303), so the lower legs hang over a 60-unit drop; the LAND under that edge is ~1177.
  `ReturnToRogue` now puts the player 200 units ahead of him at `ROGUE_Z - 79.2` (LAND 1176.8 there, clear of the
  small rock `0548FC` and the cart). A save from before moves him on load. Voice type unchanged, so his 15 lines stay.
  Plugin and script redeployed 2026-11-19 evening; the face still waits for the RaceMenu export (`tools/04`).
- **Seated for good (curator, 2026-11-19, from the first look: standing beside the rock, mouth wrap still on):** the log
  showed why: placed on the seat at 22:30:10, RaceMenu's preset at 22:30:22 (`TRUE`), and the head rebuild reset his
  3D, stood him up and slid him 154 units down the rock (sit state 0) - under the 200-unit re-seat rule, with no
  navmesh for the sit package to walk back. Now: the idle tick re-seats him whenever `GetSitState() == 0` (not in
  dialogue, no run on), `ApplyDakeyrasFace` waits 2 s after the preset and seats him again, and *not be aggro'd by
  enemies / npc*: `SetGhost(True)` every pass (no hit lands, no combat AI picks a ghost), Confidence Foolhardy (never
  flees; still Unaggressive / HelpsNobody), and his own sit package `ZFW_DakeyrasSit 0x83C` (`_DefaultSitLinkedRef`
  minus ObserveCombatBehavior, GreetCorpseBehavior, ReactionToPlayerActions, FriendlyFireComments,
  AggroRadiusBehavior, WorldInteractions; `InterruptOverride` None) so a fight beside him does not stand him up.
  **The mouth wrap** is its own shape, `BBHatMaskBCollar`, in the Tracker cuirass mesh (Pretty Enderal Armory's copy
  wins): `tools/05-build-dakeyras-cuirass.py` writes `meshes\Zenderal\FogWood\DakeyrasCuirass_0/_1.nif` with that
  shape's NiAVObject Hidden flag set (nothing else touched), ARMA `0x83A` (Pretty Unique Sets' winning addon on the
  `_1` copy, first-person model Pretty's) + ARMO `ZFW_DakeyrasCuirass 0x83B` (the base cuirass minus set script, set
  enchantment and description) replace `0508C6` in outfit `0x820`; `SetOutfit` runs once per `OUTFIT_VERSION`
  because an existing actor keeps his old outfit's items (the hood was still his). Meshes in Patch Collection, not
  committed; rerun `tools/05` after a Pretty update.
- **Second look (22:41):** seated (the watchdog re-seated him 3 s after the load: the log), on the east edge, *the
  wrong side of the rock*, and the wrap still on although `SetOutfit` had run. The curator's drawing: the front-left
  of the rock seen from the south, legs over the edge, facing the viewer. `ROGUE_VERSION` 4: the seat at (-80200.8,
  42783.0, 1277.6) facing 195 = the crown's south-west edge (102 units out at heading 210; the surface ends within
  20 units ahead); the LAND rises to the south-west (1266 two hundred units out), so his feet are only 12 above it
  there and the player returns 200 ahead at `ROGUE_Z + 3.4`. The wrap: `SetOutfit` with the outfit the record
  already names changes nothing for an actor already wearing the old items, so `OUTFIT_VERSION` 2 takes the old
  cuirass and hood off him by form (`RemoveItem`), sets the outfit, adds and equips the new cuirass, and logs what
  is worn on the body; and `tools/05` now also detaches `BBHatMaskBCollar` from its parent node (in case the
  engine ignored the Hidden flag on an armour shape; the file is 4 bytes shorter). **Seat verified in game 2026-11-19
  (curator: "he's sat where he needs to be now")**; wrap gone and face right the same night, **but no goatee**. The goatee
  is `BoP_new_mustache_01b 000974` of the ESL-flagged `Beards of Power.esp`, and the curator's `.jslot` names it
  `Beards of Power.esp|032974` (the light index bits folded into the id) with no Beards of Power in its `modNames`,
  while the six parts from full plugins all came through. `tools/06-build-dakeyras-preset.py` rewrites the curator's
  file as `ZFW_Dakeyras.jslot` (light-plugin parts named by local id, the plugin added to `modNames`, nothing else
  changed) into Patch Collection, and `DAKEYRAS_FACE_VERSION` 2 loads that one. **Still no goatee (2026-11-20)**, so
  `EnsureGoatee` now sets it through the engine itself after the preset and on each idle pass: when his actor
  base's facial-hair part (`GetIndexOfHeadPartByType(4)`) is not `000974:Beards of Power.esp`, `Actor.ChangeHeadPart`
  + `QueueNiNodeUpdate`, logged. Unverified.
- **Level 90, a pistol and a dagger, the perks (curator, 2026-11-20):** the record's level is 90 (CombatRogue's class
  weights give the skills). By script once per version, by FormID so the plugin masters nothing new: `EnsureGear`
  gives and equips (prevent-removal) a Flintlock Pistol `000838:AdventurerFlintlockPack.esp`, 30 Flintlock Bullets
  `000800:Zenderal - Flintlock Overhaul.esp` and a Steel Dagger `019E7F` (the pistol sheathes into the IED holster);
  `EnsurePerks` adds the Trickster tree's bow perks (Concentration, Rapid Shot, Strong Bowstring I/II, Fatal Shot I/II,
  Eagle Eye, Master of the Bowstring, Ranger, Shadow Player) and the whole Blade Dancer tree (Mercenary I/II,
  Combat Stance, Carnage, Blade Master, Bone Breaker, Vortex Blades, Bypass Defenses, Critical Hit I/II, Sprint
  Thrust, Calm Hand, Double Vortices I/II, Savage Blow, Stunning Blow), 26 records with no player-only conditions
  (`arch-docs/perks/perks.json`; the list's EGO / Perk Overhaul versions win). *Immortal* he already was: Essential +
  ghost. The log of the next visit: outfit 0x83B worn, preset TRUE, goatee set (his facial-hair slot was empty), gear
  given, 26 of 26 perks. **The pistol hung on his back** (curator): the IED holster rule exists for NPCs too
  (`DefaultConfigUser.json` default_npc: both staff nodes, hand-has-keyword -> `MOV ZenPistol*`, CME transforms), the
  preset carries no staff-node positions, so either the pistol was not equipped (a carried staff shows in IED's slot
  display on the back) or it sat in the hand the rule did not reach. `GEAR_VERSION` 2 equipped the dagger right and
  the pistol left by slot (`EquipItemEx`) and logged both hands: still on the back (other pistol NPCs do holster at
  the hip, the curator says). Version 3 probed his skeleton once per load (`ProbeHolster`) and called `IED.Evaluate`:
  the holster nodes `MOV ZenPistolRight/Left` exist on him, at the hip, but at exactly `MOV BOLTXP32`'s position,
  with none of the CME offset IED's default_npc rule gives every other NPC, and the sheathed-staff node `WeaponStaff`
  stayed 30 units above the pelvis: **IED's gear positioning skips him** (ghost? seated on a chair marker? a
  RaceMenu-rebuilt base? cause open). Three experiments the same night, one visit each: RaceMenu node destinations
  (`NiOverride.SetNodeDestination` of both staff nodes onto the holsters, the mechanism XPMSE positions NPC weapons
  with) with `UpdateNodeTransform`; then with IED blocked on him and `UpdateAllReferenceTransforms`; then with a 3D
  rebuild (`QueueNiNodeUpdate`): the node never moved. Version 4 (`ce1cc3d2`) stopped making him wear the pistol
  (removed from his inventory) and hangs it as an **IED custom display** (`IED.CreateItemActor`) on the holster
  node; version 5 (`ff316711`) targets the gear node `ZenPistolRight` at the chain's end (IED refused the MOV node).
  Both failed silently, and so did the blocking experiment: **every IED API call had passed `"ZFW"` as `asPlugin`,
  and IED's Papyrus API (`IED.psc`) wants a loaded plugin's FILE NAME there** - `CreateItemActor` returned False,
  `AddActorBlock`/`RemoveActorBlock`/`DeleteAllActor` did nothing, and the curator saw him with no pistol anywhere.
  Version 6 (`3a77c75b`) passes `PLUGIN_FILE` and tries `ZenPistolRight`, then `MOV ZenPistolRight`, then the vanilla
  hip node `WeaponAxeLeft` as a control, logging each (`ZFW: Dakeyras' gear (version 6): ... pistol display on ...
  created <Bool>` and the two fallback lines before it). The dagger stays in his right hand (the AI unequipped it
  once; each version-6 pass re-equips it out of combat). Unverified: the curator tests next. If the display still
  fails: open IED's menu on him in game, or carry the pistol mesh on an armor piece, or find why IED skips him.
- **Dev mode (curator, 2026-11-20: "allowing me to use console and TGM"):** [`FogWoodDev`](FogWoodDev.md), the
  curator's own never-shipped plugin `Zenderal - Fog Wood Dev.esp` (one GLOB, `ZFW_DevMode` = 1; MO2 mod
  `Zenderal - Fog Wood Dev (testing)`, Wabbajack Ignore). `DevMode()` in the arena script (`Game.IsPluginInstalled`,
  then the global) keeps the console from ending a run, and `Immortal()` (god mode **and** no dev mode) replaced the
  four god-mode refusals - the dialogue global `ZFW_GodMode` included, so Dakeyras takes an immortal. `StartRun`
  logs and notifies when it is on. Unverified.
- **"Keeps standing up and not sitting back down" (curator, 2026-11-20 evening):** both of the day's loads logged him
  seated (sit state 3, package `0x83C` current) but **`linked False`**: the seat link set with Papyrus Extender's
  `SetLinkedRef` does not survive a save/load, while his sit package `ZFW_DakeyrasSit` targets the linked reference.
  The saved furniture state held him for six minutes; the first package re-evaluation (18:43:55) found no target, he
  fell to his sandbox package `01B217` and wandered (116, then 18-38 units off), and the watchdog's `MoveTo` +
  `EvaluatePackage` every 10 s had nothing to seat him in. Fix: `EnsureRogue` re-links on every pass when
  `GetLinkedRef() != SeatRef` (logged `ZFW: Dakeyras' seat link was missing: linked again`), and `SeatRogue` re-links
  before it evaluates. If the link is lost within a session too, the lasting fix is a quest alias for the seat with
  the package on an alias stack. Unverified.
- **Kept:** the exit stone in the wood (`0x961`, `ZFW_StoneScript`) and its run-time box; the `EnterMsg` path in
  `StoneActivated` is only reachable through a console-placed stone now.

## Postmortem: the bodies that came back (co-op, 2026-11-10)

Two mechanisms, both outside the arena script, both read off the host's logs of the 2026-11-10 session (Papyrus
`Papyrus.1.log` 00:40-01:11, `overwrite/SkyrimTogetherReborn/logs/tp_client.log` 00:48-01:11).

**1. Skyrim Together hands a deleted corpse to another player instead of removing it.** When any local actor
leaves the game - unloaded *or* deleted - the client's `OnActorRemoved` → `CancelServerAssignment` sends the server
`RequestOwnershipTransfer{Relinquish}` for an actor it owns (`Transferring ownership of local actor`, 202 times that
session); the server's `OnOwnershipTransferRequest` then looks for the next player in range and only removes the
character when nobody can take it (`TransferToNextOwner`; a *player summon* is the one case it removes at once). So
every corpse `Doom`/`DeleteDoomed` deleted on the host lived on, owned by GreaseBall or Yamato, visible on their
screens, and when the host left and re-entered the wood the server sent them all back as
`CharacterSpawnRequest ... dead: true` - **89 of them within seven seconds at 01:06**, right as the second run began.
With quest sync off each player's arena is its own quest, so the other players' waves' corpses arrive the same
way. Host-side answer: `SweepCorpses` (above) deletes them locally each wave; they return on the next re-entry
until the client tells the server a *deleted* temporary should be removed everywhere (the client can tell: the
removal scan still sees `IsDeleted()`/`IsDisabled()` on the actor; the server already deletes temporaries on
`NotifyRemoveCharacter`). That is the Skyrim Together task, not this patch's.

**2. Every synced death pays the host EP, and 100+ of those spun on Enderal's level-up lock.** Enderal's
`_00E_EPOnDeath.OnDeath(akKiller)` pays `RewardExp` when the killer is in `EPFaction` **or when `akKiller` is None**.
A death another player caused reaches the host as a state change (`Killing actor ... to match server state`, or the
health broadcast), with no killer actor - every one of the 455 `OnDeath` frames in the session's stack dumps had
`[akKiller]: None`. The arena takes the host out of `EPFaction`, which stops the host's *own* kills from paying,
and nothing else: each synced kill called `_00E_EPHandler.GiveEP(225)` → `receiveEP` → `_LockLevelUpSystem`, a
spinlock on `Utility.WaitMenuMode(0.1)`. From 01:07:19 the VM logged `Suspended stack count is over our warning
threshold` every minute with 103-123 of these stacks waiting, which is the Papyrus budget gone: our one-second
loop, `Disable()` and `Delete()` crawl behind them. Fixed in the shipped fork of `_00E_EPUpdateFunctions`
(`receiveEP` returns before the lock when the player is outside `EPFaction 039DCE`,
[`FeverDeathLatchFix.md`](FeverDeathLatchFix.md)). Solo, the player is the killer, so neither the EP nor the
storm happened; this is why the 2026-11-05 solo tests never showed it.

Also in that log: the host's companions/co-players in the hit traces are the `FF` actors named GreaseBall,
Yamato SenJi and Monk MAN (Skyrim Together builds remote players as runtime actors); the arena's `StartCombat` and
relocations only bind spawns the host still owns. What the waves should chase with several players in the wood is
an open design question, not a bug of this build.

## FormID layout

| Range | Use |
|---|---|
| `0x800` | worldspace `ZFW_FogWood` |
| `0x801` | its persistent cell |
| `0x802`-`0x803` | climate, weather |
| `0x804` | quest `ZFW_Arena` (scripts `ZFW_ArenaQuest`, alias `ZFW_PlayerAlias`) |
| `0x805` | ACTI `ZFW_FogStone` (script `ZFW_StoneScript`) |
| `0x806` | `ZFW_ArenaFaction` |
| `0x807`-`0x80B` | `ZFW_Tier1`-`5` |
| `0x80C` | retired (`ZFW_Bosses` of the first arena), never reuse |
| `0x80D` | `ZFW_Potions` |
| `0x80E`-`0x80F` | globals `ZFW_BestWave`, `ZFW_CurrentWave` |
| `0x810`-`0x811` | `ZFW_EnterMsg`, `ZFW_LeaveMsg` |
| `0x812` | retired (`ZFW_Elites` of the first arena), never reuse |
| `0x813`-`0x816` | pack-size globals `ZFW_PackFull`, `ZFW_PackHalf`, `ZFW_PackThird`, `ZFW_PackMost` |
| `0x817` | `ZFW_ManaPotions` (`0x80D` is `ZFW_HealthPotions`) |
| `0x818`-`0x819` | `ZFW_Themes` (all themes, objective index), global `ZFW_WaveSize` |
| `0x81A`-`0x81B` | CONT `ZFW_Chest` (Fogbound Cache), `ZFW_CachePotions` |
| `0x81C`-`0x81D` | global `ZFW_QuestVersion`, FormList `ZFW_Persist` (the one-time quest restart) |
| `0x81E` | `ZFW_RunMsg` (the stone during a run: call them to the stone / leave / stay; *call the next wave* until 2026-11-20) |
| `0x81F`-`0x820` | NPC `ZFW_Rogue`, OTFT `ZFW_RogueOutfit` (the Set of the Tracker) |
| `0x821`-`0x826` | the Rogue's dialogue: branch / topic / response for *Take me to the Fog Wood.* and *What is the Fog Wood?* |
| `0x827` | GLOB `ZFW_GodMode` (set by the script as the dialogue menu opens; the *Take me* answers condition on it) |
| `0x828`-`0x82B` | `ZFW_RogueHello` (Misc, HELO) + 3 Random greeting INFOs |
| `0x82C`-`0x82E` | `ZFW_RogueBye` (Misc, GBYE) + 2 Random goodbye INFOs |
| `0x82F` | `ZFW_RogueTakeRefuseInfo`: *Take me* with god mode on |
| `0x830`-`0x838` | lore topics *Who are you?* / *What walks in the fog?* / *Is there anything to gain in there?* (branch / topic / INFO each) |
| `0x839` | CLFM `ZFW_DakeyrasHair` (the preset's near-black hair) |
| `0x83A`-`0x83B` | ARMA + ARMO `ZFW_DakeyrasCuirass`: the Tracker cuirass on the mask-hidden mesh copies (`tools/05`) |
| `0x83C` | PACK `ZFW_DakeyrasSit`: `_DefaultSitLinkedRef` without the interrupts that stand him up |
| `0x83D` | GLOB `ZFW_EliteCapTwo` = 2 (2026-12-07): a theme list's optional [5], caps that theme's elites (The Restless Dead's Crystal Ghosts and Ice Storm monks, the Frostcliffs' Frost Crawlers) |
| `0x83E`-`0x840` | FLSTs `ZFW_UnsentRegulars` / `_Elites` / `_Lords` (2026-12-08): empty in the plugin; `ZFW_ArenaQuest.FillUnsent` reverts them at run start and adds the Unsent's NPC records by FormID from `Zenderal - Necromancers.esp` when it is loaded (no master). Nested in the Unsent's Host and the Fog's Legion pools as one weighted entry each |
| `0x841` | PERK `ZFW_HordePerk` (2026-12-08, hidden): Mod Attack Damage x0 + Mod Spell Magnitude x0 when the target (tab 2) is in `ZFW_ArenaFaction`; every spawn gets it in `Prepare`. `0x842`-`0x84F` free |
| `0x850`-`0x88F` | the 64 cells |
| `0x8B0`-`0x8EF` | their 64 landscapes |
| `0x910`-`0x933` | the 36 navmeshes |
| `0x950`-`0x953` | the 4 walls |
| `0x954` | entry marker; `0x955`-`0x960` the 12 spawn markers; `0x961` the exit stone's ref; `0x962`-`0x989` the 40 cache markers; `0x98A`-`0x9FF` free |
| `0x1000`-`0x337A` | 9,101 trees and floor plants |
| `0x4000`-`0x4081` | 26 themes, 5 records each: `ZFW_Theme_<X>` (+0), `_Regulars` (+1), `_Elites` (+2), `_Bosses` (+3), `_Name` MESG (+4) |
| `0x4100`-`0x4102` | NPCs `ZFW_Werewolf` (L30, +350 Health), `ZFW_WerewolfAlpha` (L45, +700, height 1.15), `ZFW_WerewolfYoung` (L15, +100, height 0.95: the first-tier pack) |

| `0x4200`-`0x4203` | GLOB `ZFW_LB_SayGate`, FLSTs `ZFW_LB_Lightborn` (7 bases, wave order), `ZFW_LB_Blessings`, `ZFW_LB_Darkness` (the wood's weather + 10 tiers) |
| `0x4204`-`0x4209` | LIGH `ZFW_LanternPost`, LIGH `ZFW_LB_AuraLight`, EFSH `ZFW_LB_AuraShader`, (`0x4207` unused), SPEL `ZFW_LB_AbLightborn`, LIGH `ZFW_LB_MarkLight` |
| `0x420A`-`0x420C` | SPELs `ZFW_LB_AbPillarWard` (Malphas), `ZFW_LB_ChronalDrag` (Esara), `ZFW_LB_BindingChains` (Irlanda) |
| `0x4210`-`0x4219` | WTHR `ZFW_Dark01`-`10` |
| `0x4220`-`0x4227` | NPCs `ZFW_LB_Tyr`, `Esara`, `Morala`, `Irlanda`, `Saldrin`, `Erodan`, `Malphas`, `ZFW_LB_SaldrinDouble` |
| `0x4230`-`0x4236` | CSTY `ZFW_LB_cs<name>` (copies of csHumanBoss2H / Missile / Spellsword / Boss1H). **Since 2026-11-28 each carries explicit melee / magic / ranged / staff equipment weights** (`scores` in tools/07: Tyr 3 / 1 / 1 / 1, Esara 0.5 / 2.5 / 3.2 / 1, Morala 1 / 4 / 1 / 1, Irlanda 2 / 1.5 / 1 / 1, Saldrin 1.5 / 2 / 1 / 3 (the pistol is staff type), Erodan 3 / 1 / 1 / 1, Malphas 2.5 / 1.2 / 1 / 1) **and is relentless** (same day, curator: "hyper aggressive when using melee, attacking constantly and fast", Tyr "doesn't really attack often"; `AGGRESSIVE` in tools/07): OffensiveMult 0.5 -> 1.0, DefensiveMult -> 0.15, GroupOffensiveMult 1.0, AvoidThreatChance 0, SpecialAttackMult 1.0, CloseRange CircleMult / FallbackMult / StalkTime 0 and FlankDistance 0.1 (Esara, the archer, keeps her distance rules), LongRangeStrafeMult 0.1, the `Dueling` flag off; and every Lightborn (and Saldrin's doubles) swings at `LB_WEAPON_SPEED` 1.4 (`WeaponSpeedMult` + `LeftWeaponSpeedMult` set at the spawn: an NPC's reads 0 and counts as 1, never modded). The combat AI scores every weapon and spell the actor holds and multiplies by its kind's weight, so the ratio decides what it draws (vanilla mages 1.3 : 7.05, spellswords 10 : 10). Until then only the magic weight was set over the source's own melee weight (csHumanBoss2H 1, csSpellsword 10): Tyr's hammer at 1 against spells at 1.5 meant he spammed spells and never swung (curator, 2026-11-28); the spellswords sat at 10 : 3 the other way |
| `0x4240`-`0x4244` | WEAP Thread of Ages (Esara), Scales of Irlanda, Golden River (Saldrin), Last Rite (Erodan), Guardian's Oath (Malphas) |
| `0x4248`-`0x424A` | ACTI `ZFW_LB_Pillar`, `ZFW_LB_Standard`, `ZFW_LB_Growth` (script `ZFW_LB_NodeScript`; the Standard on Enderal's war-camp banner `Clutter\CivilWar\CivilWarBanner02.nif` since 2026-12-07, bounds -9, -80, 0 / 17, 80, 420 - the farmhouse banner post read as one more lantern post among the wave lanterns, curator: "make them the same asset as the War banner"; **since 2026-12-08 `Raise` hangs Enderal's Nehrimese cloth `_00E_BannerNehrimesian 0EAC23` (quest property `StandardCloth`, a wind-blown MoveableStatic) at `CLOTH_HEIGHT` 390 on its crossbar, turned with the frame, and the node removes it with its glow** - the frame alone is a bare post (curator: "Tyr's banners have no banners on them, it's just the post"; Prophecy's War Banner found the same on 2026-10-22); the Growth on `Zenderal\FogWood\SporeGrowth.nif` since 2026-11-29 (tools/08, in Patch Collection) with `ActivateTextOverride` "Tear out": a touch breaks it) |
| `0x4250`-`0x425F` | MGEF `ZFW_LB_B_*`: the blessings' value modifiers (`0x425F` = Esara's Remembrance, a script-read marker) |
| `0x4260`, `0x4262` | MGEF `ZFW_LB_AuraEffect` (Light archetype + the gold shader), `ZFW_LB_Slow` |
| `0x4270`-`0x4276` | SPEL `ZFW_LB_Bless<name>`, abilities, wave order |
| `0x4290`-`0x4295` | DIAL `ZFW_LB_Arrive`, `ZFW_LB_Wounded` (Misc Idle, gated), `ZFW_LB_Attack`, `ZFW_LB_PowerAttack`, `ZFW_LB_Taunt`, `ZFW_LB_Death` (Combat) |
| `0x42A0`-`0x42D7` | INFO `ZFW_LB_<name>_<slot>`: 8 a Lightborn (arrive, wounded, attack_1/2, power, taunt_1/2, death), `0x42A0 + 8 * kind + slot` |
| `0x42D8`-`0x42E1` | The emergence (2026-11-20): WTHR `ZFW_LB_Manifest`, ACTI `ZFW_LB_Beam`, LIGH `ZFW_LB_ManifestLight<name>` x7 (`0x42DA`-`0x42E0`), FLST `ZFW_LB_ManifestLights`; fetched by FormID, no quest property |
| `0x42E2`-`0x42E3` | The spell temper (2026-11-20): hidden PERK `ZFW_LB_SpellTemper` on all 8 NPC records (Mod Spell Magnitude x0.25 at the player / teammates / commanded actors, spells without the keyword; **x0.192 since 2026-11-28, Enemy Threat's boss bonus x1.3 making the total 0.25**), KYWD `ZFW_LB_Mechanic` on `ZFW_LB_Slow` |
| `0x42F4`-`0x42F6` | Tyr's Time Bend (2026-11-28): MGEFs `ZFW_LB_SlowHands` / `ZFW_LB_SlowLeftHand` (WeaponSpeedMult / LeftWeaponSpeedMult, Mechanic keyword), SPEL `ZFW_LB_TimeBend` on the player |
| `0x42F7`-`0x42F8` | **The rush's shock (2026-11-28)**: Stagger MGEF `ZFW_LB_RushShock` (Hostile, HideInUI, PowerAffectsMagnitude, Mechanic keyword: whole under the temper) + the SPEL a melee god casts on the one it lands beside (magnitude `RUSH_STAGGER` 0.5). **The seven NPC records carry `ActorTypeBoss 090CA9` since the same day** (the double does not) |
| `0x42F9`-`0x42FD` | **Knockdown immunity (2026-11-28)**: RACE copies `ZFW_LB_Race_ImperialRace` / `HighElfRace` / `RedguardRace` / `ElderRace` (the winning record of each race the seven faces use, verbatim, minus `Playable`, plus `NoKnockdowns`, `ArmorRace` DefaultRace `000019`) + FLST `ZFW_LB_Races` (kind -> copy; `SpawnLightborn` SetRace-s each god onto it). **Never reuse: `SetRace` marks the base changed, so a save keeps each god's base on its copy.** |
| objectives 100+ | **Ability banners (2026-11-29)**: quest objectives `OBJ_ABILITY0` + n, one per `ABILITY_BANNERS` entry in tools/07 (22), shown by the generated `AbilityBanner(key)` / `ShowAbility`; waves use 10+ / 50+, the Lightborn arrivals 90+ |
| `0x42FE` | **Morala's Spore Growth glow (2026-11-29)**: LIGH `ZFW_LB_GrowthLight` (`MANIFEST_COLORS['Morala']` `#60E080`, Pulse, radius 360, no shadow), placed 40 above each growth by `ZFW_LightbornScript.Raise`, owned and removed by the growth's `ZFW_LB_NodeScript`; quest property `GrowthLight` |
| `0x42FF`-`0x4300` | **Morala's Spore Burst (2026-11-29 evening)**: MGEF `ZFW_LB_SporeBurst` (Enderal's `_00E_VoiceMyradPoisonBall 149754` copied: aimed poison projectile + explosion, PoisonResist, plus the Mechanic keyword so the temper leaves it whole) and SPEL `ZFW_LB_SporeBolt` (35 a second for 2 s), her `bolt` for `BoltTick` |
| `0x4301` | **The exit stone's beacon (2026-11-29 evening; curator: "a beacon of Light coming from it so its easy to find within the darkness and fog")**: LIGH `ZFW_StoneBeaconLight` (warm white `#FFF2C8`, radius 2000, steady, fade 2) placed 300 above the stone, with the manifest beam `ZFW_LB_Beam` stood on the stone at `BEACON_SCALE` 1.6 (its top 1638 up, the strips down to the ground) for the whole run: `ZFW_ArenaQuest.PlaceStoneBeacon` at the run's start and every tick (idempotent: back if a load or a cell purge took it), `ClearStoneBeacon` (DoomRef) at the end; quest property `WoodStone` = the placed stone `0x961` |
| `0x4302` | Tyr's time-bend in-sound (2026-12-06): SOUN `ZFW_LB_TimeBendIn` on SNDR `VOCShoutFXSlowTimeIn 0ADE24` (Papyrus plays only a SOUN, and Skyrim has none for it) |
| `0x4303`–`0x4304` | The curator's own music (2026-12-07): MUST `ZFW_LB_WaveTrack` on `Music\Zenderal\FogWood\ZFW_LB_WaveMusic.xwm` (AuraSound's "Hidden Place", the run) and `ZFW_LB_BossTrack` on `ZFW_LB_BossMusic.xwm` (Synthezx's "Tension Bow", the Lightborn waves); single tracks, no condition; the files from `tools/09` into Patch Collection, never committed |
| `0x4305` | The run's second track (2026-12-07 night): MUST `ZFW_LB_WaveTrack2` on `ZFW_LB_WaveMusic2.xwm` (AuraSound's "Bones"); `ZFW_LB_MusicWave` cycles it with the first |
| `0x4306`–`0x430B` | A theme per god (2026-12-07 night): MUST `ZFW_LB_Track_<god>` for kinds 1–6 (Esara Unbroken Bow, Morala Arco Adagio, Irlanda Burning Strings, Saldrin Iron Arpeggio, Erodan Iron Storm, Malphas Broken Bow) on `ZFW_LB_Music_<god>.xwm`; Tyr keeps `0x4304` (Tension Bow) |
| `0x430C`–`0x4311` | MUSC `ZFW_LB_Music_<god>` for kinds 1–6, `ZFW_LB_Music`'s shape on each god's track |
| `0x4312` | FLST `ZFW_LB_MusicTypes`: the seven types in kind order (Tyr = `0x42F2`), read by FormID in `ZFW_ArenaQuest.LightbornTheme` |
| `0x4313` | The run's third track (2026-12-07 night, "on rotation with the others"): MUST `ZFW_LB_WaveTrack3` on `ZFW_LB_WaveMusic3.xwm` (AuraSound's "Hide and Seek"); the run's type cycles the three in order |
| `0x4314` | SPEL `ZFW_LB_RuptureComet` (2026-12-08): Supernova's Rupture Comet `000810` copied verbatim at Magnitude 120 (the pack's 240), Esara's fourth spell in place of the pack's record, which `LightbornUnlearn` takes off a save-loaded Esara. The one record of ours referencing a pack: **Fog Wood masters `Supernova.esl`** since (`RecordData.yaml`, between High Poly Head and Beards of Power in load order) |
| `0x4318`-`0x4319` | Saldrin's Dissection (2026-12-08 night): MGEF `ZFW_LB_DissectionEffect` (Script archetype running `ZFW_LB_DissectionEffect.psc`, `EnchPurpleFXShader 05D607` as its shader) on the constant ability SPEL `ZFW_LB_AbDissection`, on the player while one of Saldrin's doubles stands (`ZFW_LightbornScript.Dissect`). `0x4315`-`0x4317` are Irlanda's Ward of Judgement (its own section below).  |
| `0x431A`-`0x4322` | **The 2026-12-08 night batch.** `0x431A` PERK `ZFW_LB_NoStagger` (Mod Incoming Stagger x0: no Chocolate Poise break) + `0x431B` MGEF `ZFW_LB_NoStaggerEffect` carrying Prophecy's `ZP_StaggerLockout 000B4C` on `0x431C` ability `ZFW_LB_AbNoStagger`: every Lightborn stagger immune (**masters `Zenderal - Prophecy.esp`**). `0x431D` MGEF `ZFW_LB_LastRiteBleed` + `0x431E` ENCH `ZFW_LB_LastRite` (fire 10, Absorb Health 20, bleed 15/s x 8 s) on Erodan's greatsword. `0x431F` PERK `ZFW_LB_BlightPerk` (Mod Incoming Spell Magnitude x0.4 on effects with MagicRestoreHealth / MagicAlchFortifyHealth / MagicAlchRestoreHealth), `0x4320` MGEF `ZFW_LB_BlightEffect` (Script archetype running `ZFW_LB_BlightEffect.psc`, PerkToApply = the perk, no shader), `0x4321` MGEF `ZFW_LB_BlightRegen` (HealRateMult -60), `0x4322` ability `ZFW_LB_AbMalphasBlight`: Malphas' Blight on the player while he stands. Next free `0x4323` |
| `0x42E4`-`0x42F1` | The constant glow (2026-11-20): MGEF `ZFW_LB_Glow<name>` x7 (`0x42E4`-`0x42EA`, Light archetype on that god's `ZFW_LB_ManifestLight`), SPEL `ZFW_LB_AbGlow<name>` x7 (`0x42EB`-`0x42F1`, abilities on the 7 NPC records) |
| `0x42F2` | Boss music (2026-11-21): MUSC `ZFW_LB_Music`, the shape of `_00E_Music_Combat_Epic_NoCond 046F7B` (abrupt in, loops, ducks 30 dB, fades out 6 s, priority 23) on `_00E_Battle_Epic_Prophet_NoCond 046F7A` ("Prophet (Epic Battle Theme)" without the generic track's IsInCombat condition); quest property `LightbornMusic`. Since 2026-12-07 on `ZFW_LB_BossTrack 0x4304` |
| `0x42F3` | The run's fight music (2026-11-21): MUSC `ZFW_LB_MusicWave`, the shape of FS's arena type `_00E_FS_NQR01_ArenaBattleMusic 043BC7` (abrupt in, loops, priority 25, no fade) on `_00E_Battle_Regular_Bloodthirst 043343`, whose own IsInCombat condition keeps it to the fights; quest property `WaveMusic`. Since 2026-12-07 on `ZFW_LB_WaveTrack 0x4303`, no condition. Next free: `0x42F4` |

A regeneration with the same `SEED` and parameters gives the same IDs. **Changing the patch size, the tree
rules or the seed renumbers the refs**: fine while nothing ships, never after.

## The themes (`THEMES` in `tools/02`, 2026-11-06; twelve of them mixed on 2026-12-08)

**Mixed themes (2026-12-08, curator: "make the Waves more varied with different enemies grouped into themes, for example
instead of 30 bears it's Wood Elementals, Bears, other woodland nature enemies; Undead can be a mix of skeletons, lost
ones and Unsent (at higher waves)" and "make sure they don't attack each other, make them not damage each other, only
the player and player summons / companions").** Twelve table slots were rewritten in place (the theme FormList IDs
`0x4000 + 5n` keep their slot): Fleshless Lost Ones, Lost Ones, Arps, Fleshless Host, Pus Beetles, Spiders, Hunting Cats,
Cave Trolls, Bears, Spirits, Ice Bears and Restless Spirits became the rows marked **mixed** below; the single-kind
bears, trolls, spiders, beetles and cats live on inside the mixes. The Unsent (`src/Necromancers`, their 54 NPC records
carry only Enderal's `_00E_EPOnDeath`) cannot sit in a FormList without a master, so three empty lists (`0x83E`-`0x840`)
are filled at run start by file name (`FillUnsent`: tier III necromancers / soulbinders / death knights / champions and
tier II squires / acolytes as regulars, tier IV as elites, the two Seconds of the Unsent as lords; `FormList.Revert()`
first, since runtime entries live in the save) and sit inside the pools as ONE weighted entry each; `PickBase` picks
inside a nested list and re-rolls an empty one, so a profile without the Necromancers plugin gets Enderal's dead.
Their Kata summons and the Entropists' Oorbayas are the casters' commanded actors, outside the arena faction (the corpse
sweep does not know them; conjurations time out). **Not attacking each other was already the case**: `Prepare` strips
every spawn's factions for `ZFW_ArenaFaction` (Ally to itself, Enemy to the player's), `IgnoreFriendlyHits`, Aggression 1,
Assistance 0 - but a friendly hit still did its damage (a Lord's frost storm, an elemental's spray), so every spawn now
also gets PERK `ZFW_HordePerk 0x841`: attack damage and spell magnitude x0 when the target is in the arena faction (tab
2 of both entry points, as Enderal's Vandal perk `069D4D` conditions its target). Companions and summons are never in
the faction. Frost audited per base (own + race `ActorEffect`, EGO's winning copies): `AbBearSnow` / `AbTrollFrost` are
resistances; the Restless Dead's frost casters are two of eight regulars, the Frostcliffs' Frost Crawler an elite under
the cap. Tiers now hold 4 / 10 / 10 / 9 / 9 themes. Unverified in game.

| Tier (waves) | Theme | Regulars | Elites | Boss | Pack |
|---|---|---|---|---|---|
| 1 (1-3), 2 | **mixed** The Undead Host (1) | 4 vanilla-race skeletons + 4 `_08E`-`_16E` Lost Ones | Conjured Guardian, Lord L35 | Lord L38 / Grotesque L20 | 1 |
| 2, 3 | **mixed** Beasts of the Heartland | Forest Elemental `11AAC6` (Morala's, AbSpriggan), Brown / Young Brown Bear, 2 wolves, 2 moss crawlers, 2 hunting cats | Cave Troll L33, Powerful Brown Bear, Shadow Stalker | Lion | 0.7 |
| 1 | Goblins | `ZEN_Goblin/Scout/Archer`, Mihail's goblin/archer/skirmisher | Arp Shaman | Goblin Chieftain | 1 |
| 1 | Wolves and Werewolves | `_10E`/`_18E_Wolf` : 2 Young Werewolves (50/50, curator 2026-11-06) | Werewolf | Werewolf Alpha | 1 |
| 2 (4-6), 3 | **mixed** Arps of the Marsh | `_17E_Arp01/02/03` + archer, 2 moss crawlers + a young one | Arp Shaman, Moss Crawler Mothers L9 / L35 | Tomb Guardian (L35 Arp) | 1 |
| 2 | Goblin Warband | berserkers, skirmishers, archers, 2x durzogs | Arp Shaman, Goblin Warlord | Goblin Chieftain | 1 |
| 2 | Lost One Warband | `_20E`-`_26E` Lost Ones + archers | Lord L35 | Lord L38 / Grotesque L20 | 1 |
| 2, 3 | **mixed** The Undead Host (2) | 3 `_25E_Skelett*` (FS) + `090BBE`, 4 `_20E`-`_26E` Lost One warband | Lord L35, Lord L38 | Lord L38 / Grotesque L20 | 1 |
| 2 | Vatyrs | `_15E_VatyrVar01-03`, `_20E_Vatyr/02/03` | Vatyr Leader L24 | Vatyr Leader L35 | 1 |
| 3, 4 | **mixed** Sands of the Powder Desert | 4 Withered Lost Ones + their mage, Desert / Sand Spider, Pus Beetle | Lord L38, `_31E_Pusbug` | Desert Spider Queen | 1 |
| 3 (7-9), 5 | Withered Lost Ones | `_30E_LostOneDesert01-06` + mage | Lord L38 | Grotesque L50 | 1 |
| 4, 5 | **mixed** Wardens of the Starling Vault | Starling Spiders L20 / L35 (shock), Starling Sentinels L30 / L45 | Starling Centurion L35 | Starling Centurion L50 | 0.7 |
| 2, 3 | **mixed** Vatyr Beastmasters | `_15E_VatyrVar01-03`, 2 wolves, a hunting cat | Vatyr Leader L24, Shadow Stalker | Vatyr Leader L35 | 1 |
| 3, 4, 5 | Snow Wolves and Werewolves | Young Snow Wolf, Snow Wolf, Elemental Wolf : 3 Werewolves (50/50) | Werewolf Alpha | Werewolf Alpha | 1 |
| 4 | **mixed** Entropists and their Oorbayas | 2 EGO Oorbaya summoners L30 (the base-record `047D94` casts Ice Spike: out), Oorbaya Creep L40 + undead creep, 3 L20 bandit thralls | L30 / L33 Wild Mages | the Oorbaya-summoning Wild Mage | 0.7 |
| 4, 5 | **mixed** Beasts of the Frostcliffs | 2 snow wolves, Ice Bear L29 / L45, Ice Troll L26 / L50, Old Mammoth L25 (frost resistances, no frost damage) | Frost Crawler (frost slow, **at most 2**), Glacier Hound | Ice Troll L50 / Old Mammoth L55 | 0.5 |
| 3, 4 (10-12) | **mixed** The Restless Dead | 2 Conjured Guardians, Ancestral Spirit (frost volley), 2 Spectral Apothecarii (one casts Ice Spike), 3 Lost Ones (Spirits + Restless Spirits merged; Ancestral Spirit + Crystal Specters L20/30 until 2026-12-07) | Crystal Specter L40, Monk ghost L40 (Frostwind), **at most 2** | Monk ghost 02 L40 | 1 |
| 4 | Vatyr Warband | `_30E_Vatyr01-03` | Vatyr Leader L35 | Vatyr Leader L55 | 1 |
| 4, 5 | Lords of the Lost Ones and their Dead | 1 Lord L35 : 3 Withered Lost Ones (melee) | Lord L38 | Lord L55 | 0.5 |
| 5 (13+) | Elder Vatyrs | `_45E_Vatyr01-03` | Vatyr Leader L55 | Vatyr Leader L55 | 1 |
| 5 | **mixed** The Fog's Legion | 2 Elder Vatyrs, Grotesque L20, Lord L35, a Lost One and a Vatyr warband fighter, the Unsent regulars (nested list, 1 in 7) | Lord L38, Vatyr Leader L55, the Unsent elites | a Second of the Unsent / Lord L55 | 0.7 |
| 5 | Grotesque Lost Ones | Grotesque L20 | Grotesque L50 | Grotesque L50 | 0.35 |
| 1, 2 | Bandits (humans, 2026-11-06) | 6 L10 bandits + 3 archers | L17 / L20 bandits | L20 bandit | 1 |
| 3 | Marauders | 5 L20 bandits + 2 archers | Mercenaries L25 | Mercenary (High Elf) | 1 |
| 2, 3 | Wild Mages and Thralls | 4 L20 bandit melee : 3 L12/L26 Wild Mages (a whole wave of casters was too much, curator 2026-11-06) | L30 / L33 Wild Mages | the Oorbaya-summoning Wild Mage | 0.7 |
| 4, 5 | **mixed** The Unsent's Host | 4 Withered Lost Ones, Lord L35, the Unsent regulars x3 (nested list: ~3 in 8 spawns; tier III necromancers / soulbinders / death knights / champions, tier II squires / acolytes) | Lord L38, the Unsent elites (tier IV) | a Second of the Unsent / Lord L55 | 1 |

Humans: Enderal's generic bandits, Wild Mages and mercenaries (the `_RangeNNNN`/`_Aggressive` suffix is only the
base's aggro variant); their gear goes with `RemoveAllItems` like every other corpse. Never the `NoRespawn` (Unique)
bandits. Not used, on purpose: elementals (hit registration, above), goblin shamans (lightning crash), Mihail-race
skeletons (horde crash), Oorbayas and wisps as regulars (floating), Nehrimese soldiers and Rhalata (main-quest
factions). **Never a horde that is all frost** (curator 2026-12-07: "it completely just removes the players stamina"; frost
damage takes Stamina with Health): Crystal Ghosts are Ice Wraiths (race bite `crIceWraithBite` = Health + Stamina), so
they are elites only, two at most (below).

## Regenerating

```
python -I src/FogWood/tools/01-build-wood.py
python -I src/FogWood/tools/02-build-arena.py
```

Then compile `Scripts/source/` with the `papyrus-compile` recipe (Papyrus Extender's source, Prophecy's
`src/Prophecy/Scripts/source` (`ZP_Aim`, since the lantern posts), RaceMenu's `papyrus-source/racemenu` (`CharGen`,
`NiOverride`: Dakeyras's face) and IED's `mods/Immersive Equipment Displays/Scripts/Source` (his pistol display) must be
on the import path;
`IgnoreFriendlyHits` is on `ObjectReference` in Enderal's and SKSE's source). `tools/02` reads the Snow Wolf's record
from `reference/base-2.1.4.4/Skyrim/Npcs/` and the creature overriders from `reference/mods/`, so both must be
serialized. Deploy: the `.esp` and the four `.pex` into **`mods/Zenderal - Patch Collection`** (the plugin loads after
`Zenderal - Goblins.esp`, its master). Since 2026-11-06 (list 0.9.4, Patch Collection 1.8) Fog Wood ships inside Patch
Collection; the standalone MO2 mod `Zenderal - Fog Wood` is gone (backup in
`E:/Zenderal-backups/2026-11-06-compile-prep/`), so don't let a deploy recreate it.

The script asserts every ID budget, the navmesh edge interpretation, and that no copied ref still points at
another form. **Then `python -I src/FogWood/tools/07-build-lightborn.py`** (the second layer below; 02 keeps its
files but rewrites the quest 07 patches, so 07 always runs after 02), `python -I src/FogWood/tools/08-build-growth-mesh.py`
(Morala's Spore Growth mesh, written straight into Patch Collection), compile the four scripts (`ZFW_ArenaQuest`,
`ZFW_LightbornScript`, `ZFW_LB_NodeScript`, `ZFW_PlayerAlias`), deploy.

## The second layer (2026-11-20): darkness, lantern posts, the Lightborn

Curator's requests, 2026-11-20: the wood darker each wave; lantern posts spawning each wave so the player can pick
a spot to hold; the seven Lightborn - Tyr, Esara, Morala, Irlanda, Saldrin, Erodan and lastly Malphas, Enderal's
own book's seven (the curator first named Eon, Cuthbert, Qyra and Lethani, then asked for the canon names) - as extremely
strong bosses with their own weapons, fighting styles and strong magic, voiced (lines written here, recorded by the
curator), each granting a buff when killed; armour = the Dread Sovereign Elven Armor (Nexus 183403, FafnyB; the
seven reference renders the curator sent); Malphas casts Dark Hierophant Magic; and a table of fight identities
(Malphas the sacred guardian behind blessed pillars, Tyr the war leader calling formations under standards, Esara the
keeper of hours and memory who slows, rewinds and marks a future strike, Morala the life-giver turned life-taker
feeding on growths, Irlanda the judge who punishes sins, Saldrin the seer with doubles and memories, Erodan whose
shadow-and-fire slips his grip; the curator's table, written for the first names, mapped onto the canon ones). Everything generated by `tools/07-build-lightborn.py` into the `0x4200` block
(table above); unverified in game.

**Darkness.** Ten WTHR copies of the wood's weather (`ZFW_Dark01`-`10`) with every colour scaled by `1 - DARK_STEP t`
(0.075 since 2026-11-28: tier 10 = 25%; the fog far distance stays the wood's own 2500 / 2250 on every tier, curator:
"lower the fog and have the darkness get more intense instead" - until then it closed to 1100 and hid the lanterns);
`ZFW_LB_Darkness` lists the wood's own weather first. **The tiers never darkened before 2026-11-28:** `scaled()`
counted the YAML quote as a hex digit and read every colour one digit late (`'#001D2023'` -> r 01, g D2, b 02), so
tier 1's ambient was `#0000C101`, a green, and the emergence weather's colours were as random; the base ambient's
half is now asserted in tools/07. `ApplyDarkness(wave)` forces tier 0 as the run starts and `SetActive`s tier `wave - 1` (capped) at each wave;
`EndRun` releases the override so Vyn's climate resumes at the Rogue. **A Lightborn wave is tier 0, the wood's own
light (2026-11-29; `LightbornWave`, the kind-or-minus-one helper `SpawnWave` uses too)**: the curator's recording of
16:15 had wave 5 land in the manifest murk (tier 7's colours in heavy fog) and stay there, because `RestoreDarkness`
put the tier back at the weather's own pace - "all the light goes away once the lightborn spawn in, lets keep the
woods lit up when fighting Lightborn". The restore is accelerated now; the next wave's tier fades in after the god.

**Lantern posts.** LIGH `ZFW_LanternPost` = Riften's `RTLampPost01.nif` on a flickering 1100-unit warm light (no
shadow; fade 1.25 since 2026-11-28). **Since 2026-11-28 `PlaceLanterns` plants ONE post a wave, further out into the
wood each time, and they all stay lit until the run ends** (curator, after a first build had three round the player:
"don't spawn lantern posts next to each other, 1 should spawn per wave spanning further out"; before that day three
stood on far cache markers, lost in the fog): wave w's post is `LANTERN_FIRST` 450 + `LANTERN_STEP` 160 x w from the
entry (`LANTERN_MAX` 2400 from wave 13), on a golden-angle spiral (w x 137.5 degrees) so no two neighbours share a
direction, the angle stepping 47 degrees on until the spot is `LANTERN_APART` 450 from every standing post
(`FarFromPosts`), snapped to the centre of its 256-unit lattice cell (`CellCentre`; tools/01 puts the trunks on the
vertices, so a centre is 128 clear of every tree) and set on the ground by Prophecy's `ZP_Aim.GroundBelow` ray cast
from a placed `XMarkerHeading` (no collision of its own; the entry's height when the ray finds nothing; `ZP_Aim.pex` +
`ZenProphecyRage.dll` ship in Patch Collection). `LanternPosts` holds 40 slots (`LanternPartRefs` 80, the hanging
lantern + flame), the 41st post recycles the first's; `ClearLanterns` at the run's end (`DoomRef`: disabled now,
deleted on a later tick) also empties the 2026-11-20 `Lanterns` / `LanternParts` of older saves; `LanternMarkers`
stays all -1 so `PlaceChests`' `IsLanternMarker` is inert. `ZFW: wave N: lantern post` in the log. **The lantern itself (curator, 2026-11-20: "lantern posts spawn but no lanterns
connected to them"):** the Riften mesh is a bare pole with a hook (its arm ends at local (0, -107, 243)). Enderal's
own Riverville cells hang STAT `Lantern 09151C` (`Clutter\Common\CandleLantern01.nif`) at local (0, -95, 189) and the
candle flame MSTT `TESTCandleFlame01 0B9FAD` at (0, -93, 191) under it (33 posts in 16 cells measured; the offsets only
cluster with Skyrim's clockwise yaw: world x += ly·sin ψ, y += ly·cos ψ), plus a night-only 512 light we don't need
(the post's own light fills). `HangLantern` places those two with each post, turned with it, by FormID from
Skyrim.esm; `LanternParts` holds them (an older save gets the array on first use). Unverified in game.

**Lightborn waves.** Every `LIGHTBORN_EVERY` = 5th wave up to the seventh (5, 10, ... 35) is one Lightborn in
slot 1 instead of a horde (`SpawnLightborn`): `Prepare`d like a spawn, `AttackDamageMult` `LB_DAMAGE_MULT` (1.0 since
2026-11-20, was 1.6), scale 1.06, banner
objective `OBJ_LB0 + kind` ("the fog takes the shape of ..."), then **the emergence** (curator, 2026-11-20: "emerge
from the darkness with flourishes of light and heavy fog", levitating), about 9 s: `ManifestSpot` picks a cache or
spawn marker 350-900 units from the player, the one most in front of them (a clear lattice vertex at ground height;
a lattice cell centre was considered and dropped: no ground height for it). `ManifestBegin`: the `ZFW_LB_Manifest`
weather (tier 7's colours, fog far 900/850; the tiers keep the wood's 2500/2250) `SetActive(True, True)`, Nocturnal's floor
rumble `QSTTG09NocturnalFloorRumbleSD`, four `FXMistLowSwirls01Long` at 170 units round the spot (scale 1.6), the
god's own flickering light 140 above it (`ZFW_LB_ManifestLight<kind>`, radius 700: Tyr war gold, Esara pale blue,
Morala green, Irlanda white, Saldrin violet, Erodan ember, Malphas holy gold) and `ZFW_LB_Beam` 1024 above it, the
way Argent Verdict's Smite stands Kittytail's Absolution beam (`VerdictSmiteBeam.nif`, in Patch Collection; our
own ACTI on the same path). 1.5 s: `ExplosionIllusionMassiveLight01` at the spot. 3 s: the shape is `MoveTo`-d
onto the spot itself (origin at ground height since 2026-11-28 afternoon; 160 above it until then, see the section on the
rise below), `SetRestrained` (its AI must not cut the idle), `Enable(True)` fades it in, alpha 0.5, the
ghost shader, then `IdleNocturnalEnter` + `IdleNocturnal_Rise` - the vanilla Nocturnal idles Enderal's own Father
fight (`_00E_FS_NQR05_BossFight_FatherSC.Levitate`) sends to float a humanoid NPC; all five Nocturnal events are
in the list's Pandora graphs (checked 2026-11-20; the Dragonborn `IdleTelvanniTowerFloatUp/Down` are too, kept as
the gentler alternative) - then `MoveTo(spot)` once more (the set-up took seconds under load) and `SetAngle` to face
the player, and the Enter clip lifts the body up through the earth - hidden (alpha 0, `Enable` without fade) until the
events are sent, `MANIFEST_ALPHA` 0.65 at once after them, since 2026-11-29 (`ZFW: the shape rises out of the ground` logs the
lowest foot every 0.25 s for 2.5 s; before, once at 0.5 s; until 2026-11-28 afternoon a 3.5 s `TranslateTo` drifted the
shape down from 160 up instead),
**the landing (2026-11-28 morning, curator: "floated down and then raised out of the ground")**: the Nocturnal
clips (`NocturnalRisingPool_Enter/Idle01/Exit.hkx`, read out of `Skyrim - Animations.bsa`: 5 / 3 / 5 s, no extracted
root motion, the offset lives in the bone tracks) move the body, not the actor - Enter rises it out of the pool from
below the actor into a hover above, Exit sinks it back below; the exit played on the ground and cut after 1.5 s left
the body under the terrain, and combat snapped it up. No exit now: Enter is let finish (`MANIFEST_ENTER_CLIP` 5 s),
the lowest foot's height over the origin is read (`LowestFootZ`, SKSE `NetImmerse.GetNodeWorldPositionZ` on
`NPC L/R Foot`), the actor is translated down by that less a standing foot (the player's, else
`MANIFEST_FOOT_HEIGHT` 7.5) over `MANIFEST_SETTLE` 1.5 s so the feet touch the ground, then `MoveTo(spot)` +
`IdleForceDefaultState` in one go inside the burst (the Father fight's own TeleportBack plays Exit and
ForceDefaultState back to back for the same reason); `ZFW: the shape hovers with its feet` / `landed` in the log.
Then alpha 1, unrestrained, `FXDragonPriestSmallExplosion`
(the Father fight's puff), `NPCDragonPriestCoffinAppear`, `ManifestEnd` (beam and light fade out and go, the
wood's own light back with `RestoreDarkness` - accelerated, and tier 0 on a Lightborn wave, since 2026-11-29 - the
mist stays until `LightbornCleanup`), `StartCombat`, 1 s, the arrival
line. A run that ends mid-emergence unmakes the shape (`ManifestAborted`). Forms by FormID (`PLUGIN_FILE` +
Skyrim.esm), so no new quest property and `QUEST_VERSION` stays 3. No screen flash or blur (NoScreenFlashes is
the curator's taste); the camera-attached fog art objects were considered and dropped (no vanilla MGEF uses them).
Unverified in game.

**The spell temper (2026-11-20).** Tyr's Railbolt nearly killed the curator from range (600 Health, Adept). The
records explain most of it: EGO sets Adept to 1.6x damage taken by the player, every Lightborn casts its pack's
top spells (Chaos Furnace 180, Rupture Comet 240, Gale Fans 240, Absolution 180 a second, Grand Cross 180, Railbolt
120 Health + 80 Magicka) and Enemy Threat adds up to 25% once the player holds Prophecy points. Curator: "all
offensive spells the Lightborn use need toning way down", at least 75%, and "the average player at level 50 doesn't
have 600+ health". So every Lightborn record and the double carry the hidden perk `ZFW_LB_SpellTemper` (`0x42E2`):
Mod Spell Magnitude x0.25 (`SPELL_TEMPER_TOTAL` in tools/07; since 2026-11-28 the perk itself is x0.192, `SPELL_TEMPER` =
total / `BOSS_DEALT` 1.3, because the seven are `ActorTypeBoss` and Enemy Threat's ZET_BossPerk multiplies what they deal
by 1.3 - the same division puts `LB_DAMAGE_MULT` at 0.77) when the spell has no `ZFW_LB_Mechanic` keyword (tab 1) and
the target is the player (`GetIsID Player`), a teammate or a commanded actor (tab 2), the shape of Enemy Threat's
boss perk and vanilla Necromage. The keyword (`0x42E3`) sits on the `ZFW_LB_Slow` effect, so Chronal Drag and
Binding Chains keep their slows; self-casts (Boon, Flash Heal, Chains of Light, the pillar ward) are untouched; the
packs' records are not overridden, so the player's own copies of these spells keep their numbers. At Adept the
beam is now 72 a second, the comet 96, Railbolt 48 + 32 Magicka. **Esara's Rupture Comet at 120 since 2026-12-08** (curator: "reduce the amount of damage Esara's fire spell does, considering she spams it in a large area"): her fourth spell is our copy `ZFW_LB_RuptureComet 0x4314`, Supernova's `_SS_BigExpSpell 000810` verbatim but for the magnitude (tools/07 `comet_spell`, `COMET_MAGNITUDE`), so 30 at the player under the temper and the boss bonus, 48 at Adept; `LightbornUnlearn` takes the pack's record off a save-loaded Esara. Fog Wood masters `Supernova.esl` for it, the first pack it masters (the kits are otherwise by file). What made it bad: its explosion `_SS_NukeBigExp` covers 2100 units (Area 80 on the effect; vanilla Fireball's 15 is a 320 radius), so no spot in the arena is outside a comet, and the record is `ManualCostCalc` with no BaseCost, free to her AI while Celestial Rays, Stardust and Gravity Diamond cost 409-604 Magicka: that is the spam, left as it is. The ground fire a comet leaves (`_SS_FireHazardMegaExp`: 30 s, radius 24, the shared `HazardWallofFireSpell 08F3F1` at EGO's 17 fire per 0.3 s) is cast by the hazard's `NonActorMagicCaster`, whose `GetCasterAsActor` is null (CommonLib), so whether her perks reach it is open; a 24-unit spot, left alone. The other two Constellation damage effects carry `MagicDamageFire` too, so a keyword-gated perk entry could not have singled the comet out. Unverified. **The melee cap** (same day, curator: "cap melee"):
`LB_DAMAGE_MULT` 1.6 -> 1.0 and the five own weapons 48-70 -> 28-34 (Thread of Ages 28, Scales of Irlanda 32, Golden
River 30, Last Rite 34, Guardian's Oath 32), so a power attack is at most about 200 before armor at Adept (Erodan: 34
x 1.5 skill x 2 x 1.6 = 163 + 38 fire; it was 576) and a light hit about 120; Tyr's mod hammer (23) was below the cap
and stays. Not changed: the script damage in shares of base Health (marked strike 30%, blast 15%, sin 8%), Tyr's
soldiers, whose Enderal records carry `ActorTypeBoss`, so Enemy Threat gives the level-25 spectres its boss package,
and Saldrin's Nature's Fury, which disarms the player. Unverified in game.

After wave 35 (2026-12-08 night, curator: "after killing all the lightborn, have them spawn in pairs every 5 waves", "2
different lightborn not 2 of the same") every fifth wave brings a PAIR: `LightbornWave` / `LightbornPairWave` give pair p =
wave / 5 - 8 the kinds 2p and 2p + 1 modulo 7 (40 Tyr + Esara, 45 Morala + Irlanda, 50 Saldrin + Erodan, 55 Malphas + Tyr,
60 Esara + Morala...), so every god returns in turn and never beside itself; `SpawnLightborn(kind, abSecond)` runs twice,
the second god emerging once the first has landed (the emergence is one blocking sequence), into `Spawned[1]` /
`LightbornRef2`, without the alias or a theme of its own (the first's plays on), banner `lightborn_pair`; `GatherAll`,
`LightbornCleanup`, the wounded line and Irlanda's sins (`IrlandaRef`) know both. No theme boss wave past 35 any more. A
Lightborn's death grants nothing since the same night (blessings below) and places the boss-wave caches as before.
Unverified. Their records:

| Kind / wave | Face + voice (Traits template) | Armour (Dread Sovereign, by FormID) | Weapon | Style | Magic |
|---|---|---|---|---|---|
| 0 Tyr, 5 | `_30E_SuntempleGuard02 0F772B`, `VT_Male_Keeper_01` | Tyrant default, helmet + mask | the mod's Chorus of Torment (`0x82B`) | csHumanBoss2H, hammer 3 : spells 1 since 2026-11-28 | Elemental Mastery (`KittySpellPack02.esl`): Flare Storm, Diamond Splash, Railbolt, Chaos Furnace |
| 1 Esara, 10 | `_00E_MQ11a_DalGalarDisciple02 0EA874`, `VT_Female_Mage01` | Sovereign default, helmet | Thread of Ages (Kiléan longbow, 28 since 2026-11-20, was 48, frost) + 200 Aeterna arrows | csHumanMissile | Constellation (`Supernova.esl`): Celestial Rays, Stardust, Gravity Diamond, Rupture Comet (**since 2026-12-08 our copy `ZFW_LB_RuptureComet 0x4314` at 120**, the pack's 240 unlearned on a loaded save) |
| 2 Morala, 15 | `_00E_Suntemple_TaliaFlammentrunk 0F770C`, `VT_Female_Noblewoman01` | Sovereign default, helmet | the mod's Soulbinder (`0xE16`) | csSpellsword | Triumvirate Druid/Shaman: Parasitic Growth, Impenetrable Grove, Bramble Growth, Fissure; Boon VI, Flash Heal |
| 3 Irlanda, 20 | `_30E_SuntempleGuard 0F7705`, `VT_Female_Keeper` | Sovereign bronze, helmet + mask | Scales of Irlanda (Selna's Rage mace model, 32 since 2026-11-20, was 52, absorb health) | csSpellsword | Prophecy's Holy Templar copies: Hallowed Flare, Sun Shards, Consecrate Dead, Sunlight Targe, Wrath of the Heavens; ward VI, Boon VI |
| 4 Saldrin, 25 | `_00E_Ark_Myradwarden_Duestertal 132E83` (Qyranian), `VT_Male_MyradWarden` | Tyrant bronze, helmet | Golden River (Zar'Ah's shamshir, 30 since 2026-11-20, was 50, shock) + a Flintlock Pistol left, 60 bullets | csSpellsword | Obscure Magic (`KittySpellPack01.esl`): Radiant Oppression, Celestial Vortex, Storm Zone, Water Globe, Blazing Frost, Nature's Fury |
| 5 Erodan, 30 | `_00E_MQ07b_Brigant 0A9622`, `VT_Male_Nehrimese_Officer01` | Tyrant dark, no helmet | Last Rite (Sanguine greatsword model, 34 since 2026-11-20, was 70, fire) | csHumanBoss2H | Abyssal Wind (`Aero.esl`): Gale Fans, Dancing Blades, Twister, Bladed Poison Bolt; Entropy: Deathstorm, Death Spark, Chaosnova |
| 6 Malphas, 35 | `_00E_CapitalCityPriesterTalgin 0BECF9`, `VT_Male_Priest` | Tyrant dark, helmet + mask | Guardian's Oath (Al'Rashim's model, 32 since 2026-11-20, was 60, Lightbringer) + Masterly Keeper Shield | csHumanBoss1H | Dark Hierophant (`Ghostlight.esl`): its NPC Penance, Absolution, Retribution, Grand Cross; Chains of Light; Boon VI (Ordinance of Light out since 2026-12-05) |

Levels 70-100, HealthOffset 3,000-5,500, Mana 900-1,800, every skill 100; ability `ZFW_LB_AbLightborn` = the
aura (Light archetype on `ZFW_LB_AuraLight` + `ZFW_LB_AuraShader`, GhostFXShaderNew recoloured gold with its
grayscale flags off so the colour keys count) + **60 magic / 40 elemental resistance** (`LB_RESIST_MAGIC` / `LB_RESIST_ELEMENT` in tools/07; 40 / 30 until 2026-11-28, curator: "good resistance to spells"; an elemental spell lands at 0.4 x 0.6 = 24%, any other at 40%; the engine caps each resistance at 85, which Malphas' pillar ward reaches). **The constant glow (curator,
2026-11-20: "the lightborn need to constantly have a Glowing Aura, the darkness makes it so you can't find them in the
fog"):** the 320-unit gold flicker and the near-transparent membrane were not enough under the darkness tiers. Each
NPC record now also carries `ZFW_LB_AbGlow<name>`, an ability whose effect is the Light archetype on that god's own
`ZFW_LB_ManifestLight<name>` (the emergence lights, now radius 1000 and FadeValue 2, were 700 / 1: Tyr war gold, Esara
pale blue, Morala green, Irlanda white...), so the fog around each one glows in its colour from the landing on - the
shape Enderal's own `LightFFSelfConstant` uses. The membrane shader gained body (fill alpha 0.1 -> 0.5, edge pulse
0.25 -> 0.4, sparks 40 -> 90); it also serves as the manifest and rewind shader. Unverified in game. **Faces through `Template` +
`TemplateFlags: Traits`** on Enderal NPCs whose facegen ships in the BSA (the list's Creation Kit exits at launch,
so nothing new can be baked); Traits also fixes race, sex and VOICE TYPE, which is why the templates were picked by
voice: each Lightborn's recordings go into that voice type's folder. **Gear by `Game.GetFormFromFile`**
(`LightbornGear`, generated between markers in the quest script): the armour mod's permissions allow patches that
require it and carry none of its files, so the plugin is installed as its own MO2 mod (`Dread Sovereign Elven
Armor`, the CBBE main file since 2026-11-20 - the list's female body; the Vanilla-body file came first) and
nothing of it is copied or mastered; a missing plugin leaves the Lightborn in whatever Enderal gives them, and every
spell has an Enderal NPC fallback (`Learn`). The five own weapons are EGO/Enderal records copied by `tools/07`
(`weapon()`): name, damage, a Skyrim.esm enchantment (an EGO-only one would master EGO: asserted), EGO-only
`FirstPersonModel`/keyword references dropped. Malphas' pack: `Ghostlight.esl` installed from the curator's
download as `Dark Hierophant Magic` (plugin + BSA only) with a cleaned copy from `KittytailsPacksClean` (its CELL
group = Dawnguard's `DLC1FalmerTemple01`, dropped; 22 records); both plugins enabled in Ultra and the co-op
profile, `Ghostlight.esl` after `Supernova.esl`, the armour plugin after Grievous Rose.

**The fights** (`ZFW_LightbornScript`, one on each NPC record with `Kind`, a 2 s tick; nodes are ACTIs with
`ZFW_LB_NodeScript`: `Setup(owner, hits, tag)`, every hit from outside the arena faction takes one, a spell or
power attack two, zero = burst + `NodeBroken`):
- Tyr: at 75 / 50 / 25% Health he raises a standard (`CivilWarBanner02` since 2026-12-07, was `FarmBannerPost01`; the Nehrimese cloth `0EAC23` hung on it since 2026-12-08; 10 hits) and calls a formation - shield
  wall (3 Conjured Guardians `107183`), archer volley (3 ghost archers `04807E`), cavalry charge (2 Ancestral
  Spirits `0B631B` at SpeedMult 160); soldiers under a standing standard regain 6% a tick; the standard breaking
  kills its call. **Time Bend** (curator, 2026-11-28: "Tyr should slow time and melee as well as spells", then "his
  time stop shouldn't affect his speed, only ours"): 20 s into the fight and every 40 s after (12 s and every 20 s until
  2026-12-08, when every Lightborn slow was cut: see Esara below), while the player is
  within 700 units, `TimeBend` casts SPEL `ZFW_LB_TimeBend 0x42F6` on the player: `ZFW_LB_Slow` -50 SpeedMult and
  the new `ZFW_LB_SlowHands 0x42F4` / `ZFW_LB_SlowLeftHand 0x42F5` -0.5 WeaponSpeedMult / LeftWeaponSpeedMult
  (Mutagen names the latter `LeftWeaponSpeedMultiply`) for 3 s (4 until 2026-12-08), all three carrying `ZFW_LB_Mechanic` so the spell
  temper leaves them whole; the world and Tyr run on. Cued by the Slow Time shout's in/out sounds on the player
  and the gold shader on Tyr. **Both sounds were silent until 2026-12-06:** the script cast the two SNDRs
  (`VOCShoutFXSlowTimeIn 0ADE24`, `VOCShoutFXSlowTimeOutSD 03F594`) to `Sound`, which only a SOUN is, so both
  lookups were None. The in-sound now plays through our own SOUN `ZFW_LB_TimeBendIn 0x4302` (no SOUN of Skyrim's
  wraps `0ADE24`; RAO's winning copy plays `mag_shout_slowtime_in.wav`, in `Skyrim - Sounds.bsa`). The out-sound plays
  through `MAGCloakOut 03966B` (SNDR `03F25A`, the same `mag_cloak_out.wav`): `03F594`'s own SOUN `049503` would
  stay silent, because RAO's copy plays only while the player has FS's `_00E_FS_NQR05_SlowMotionSP 02E2BD`. No
  image space modifier (the curator's taste); `ZFW: Tyr bends the player's time` in the log; `BendOff` dispels it when
  his death or the run's end cuts a bend short. The first build (same morning) slowed the world through ConsoleUtil's
  `sgtm 0.5` and doubled Tyr's SpeedMult / WeaponSpeedMult to match: the curator saw Tyr slowed too (his AI, casts and
  projectiles ran at the bent pace). The engine's own SlowTime archetype serves the player as caster only. Unverified.
- Esara: Chronal Drag on the player every 45 s, the first 25 s after her landing, never while she leaps or within 8 s of a
  leap (`DRAG_FIRST` / `DRAG_EVERY` / `DRAG_AFTER_LEAP`, `LastLeap` set by `Flee`; `ZFW_LB_Slow` -30% SpeedMult, 3 s).
  **Until 2026-12-08 every 15 s from 12 s in, at any distance, -40% for 5 s** (a third of the fight slowed): the curator,
  "reduce how often the Lightborn slow you down. Esara especially is very frustrating to fight with this as she plays
  from range and dashes away. the slow makes it almost impossible to get to her in time to deal damage" - a leap and a
  drag together left the player 700 away at -40%. The same pass cut Tyr's time bend to 3 s every 40 s and Irlanda's
  chains to 2 s once per 20 s; the magnitudes and durations are the SPELs' (tools/07 `DRAG_*`, `CHAINS_*`,
  `TIMEBEND_SECONDS`), the cadence the scripts' constants. Unverified. At 60% and 30% a rewind (shader
  tell, 3 s; three player hits break it and stagger her, else she returns to the Health she had 12 s before, a 6-sample
  log); every 14 s a marked strike: `ZFW_LB_MarkLight` at the player's feet, 2.5 s, then `ExplosionShockMass01ShockDamage`
  and 30% of the player's Health if still within 220. **Her Rupture Comet is our copy at half magnitude since 2026-12-08**
  (`ZFW_LB_RuptureComet 0x4314`; the spell temper paragraph above has the numbers and the cause of the spam).
- Morala: **the curator's design of 2026-11-29 evening ("Add 4 Spores in proximity to where she is ... if the player
  doesn't remove all 4 spores within 10 seconds she heals 25% of her health"): one planting of four Spore Growths per
  quarter of her Health lost (below 75%, 50% and 25%; `GROWTH_AT`, `Calls` counts the plantings), 280-420 units round
  HER a quarter of a circle apart give or take 25 degrees (150-260 until 20:40: "not all next to each other"), each gone
  at one hit by an actor or a touch ("Tear out"; hazards and explosions do not
  count), each lit by LIGH `ZFW_LB_GrowthLight 0x42FE` (her manifest green) on tools/08's re-lit copy of the mesh; 10 s
  after the planting (`GROWTH_WINDOW`, the tick shortened to land on the second) any growth still standing feeds her 25%
  of her base Health at once (`GROWTH_FEED`, `GrowthsFeed`) and the rest wither; all four torn out in time = nothing (the
  per-tick heal of the earlier builds is gone). Her own **Spore Burst** bolt (SPEL `ZFW_LB_SporeBolt 0x4300` on MGEF
  `ZFW_LB_SporeBurst 0x42FF`, Enderal's Myrad poison ball under the Mechanic keyword: 35 poison a second for 2 s, whole,
  not tempered) thrown by `BoltTick` every 9 s on top of her AI's casts ("her spell she shoots also seems pretty weak");
  **wood elementals** (`WoodElemental` = `_26E_ForestElemental 11AAC6`, "Wood Elemental" L26 at 1.5x Health), two every
  25 s while fewer than four of her minions live ("summon spriggans periodically" - "wood elementals"); until
  then a growth (6 hits) every 18 s up to four, which out-healed the player (recording 17:39). Her AI holds no healing
  spell since the same evening (Boon VI `_40E_SpellBoon_NPC 0DB76` and Flash Heal `_55E_SpellFlashHeal_NPC 047FFF` were
  in her list: "she just infinitely heals now" above 75% with no growth in sight); the growths are her only healing**;
  every 12 s Parasitic Growth (Triumvirate; Abyssal Noxious Stings as fallback) cast at the player.
- Irlanda: the player alias reports casts (`OnSpellCast`) and potions (`OnObjectEquipped`), the quest registers
  the four `TKDodge*` animation events while he is up; `PlayerSinned`: healing (Restoration = Light Magic, or a
  potion) costs the player 8% Health and heals her 8%; sorcery draws Hallowed Flare (Prophecy `0xA3C`, Blazing
  Spark VI fallback) at the player; dodging casts Binding Chains (-90% SpeedMult, 2 s, once per `CHAINS_COOLDOWN` 20 s; 3 s
  once per 8 s until 2026-12-08); healing and sorcery each once per `SIN_COOLDOWN` 8 s.
- Saldrin: two doubles at the start (`ZFW_LB_SaldrinDouble`, a fifth of his Health, the ghost shader, his gear by the
  same table, AttackDamageMult 0.4) and two more at 50%; at 70% and 30% three "memories" = regulars of the theme
  fought last (`MemoryBase`) at 40% Health in the ghost shader; the real Saldrin chimes every 8 s (the cue). **Since
  2026-12-08 night (curator: "Saldrin needs a buff, give him an aura that strips the players resistances by 75% while his
  clones are active spawn new clones every 10 seconds"): one more double every `DOUBLE_EVERY` 10 s while fewer than
  `DOUBLE_MAX` 6 stand (`CompactMinions` drops dead minions from the books first, so the 16 slots last the fight; the
  periodic one comes without the banner), and while any double stands the player carries `ZFW_LB_AbDissection 0x4319`
  (`Dissect`): its `ZFW_LB_DissectionEffect` script damages each resistance above zero (magic, fire, frost, shock, poison)
  down to a quarter every second and restores exactly that on finish, a buff gained or lost mid-fight followed on the next
  tick; the purple enchant sheen `EnchPurpleFXShader 05D607` is the tell, banners `saldrin_dissect` / `saldrin_mend`. The
  spell comes off the moment no double stands ("if all clones are removed your resistances return"), at `Finish`, and by
  the effect's own tick when the arena is not running or the player is out of the wood (a save loaded elsewhere). Armor
  rating is not touched. The cap of 6 is ours (the request named none): a constant.** Unverified.
- Erodan: every 10 s a shadow step to 150 units behind the player; an unstable blast (`FireBallExp01Big` at his
  feet, 3% of his own Health, 15% of the player's within 350) every `6 + 10 * health%` seconds, after which he is
  staggered and at SpeedMult 40 for 3 s (the opening). **2026-12-08 night (curator: "he does teleport behind the player but
  his attacks are not impactful enough", "I just watched a user spam light attacks with 1h sword to beat him", "give Erodan
  100% more attack speed", "make his attack absorb health on his attacks, also add a drastic bleed"): WeaponSpeedMult
  `LB_WEAPON_SPEED` x `ERODAN_SPEED_MULT` 2.0 = 2.8 (`SpawnLightborn`), and Last Rite carries our own enchantment
  `ZFW_LB_LastRite 0x431E` (was vanilla `EnchWeaponFireDamage03`): fire 10 (`EnchFireDamageFFContact`), Absorb Health 20
  (`EnchAbsorbHealthFFContact`: he heals what it takes) and `ZFW_LB_LastRiteBleed 0x431D` 15 Health a second for 8 s
  (Enderal's bloody shader `144758`), refreshed by every hit, not stacked; the bleed effect's `ZFW_LB_Mechanic` keyword takes
  the whole item out of the spell temper (`MagicItem::HasKeyword` reads the effects' keywords: EGO's own perks condition on
  MGEF-only damage keywords), so those are the numbers that land, the fire x1.3 under Enemy Threat's boss bonus. With the
  stagger immunity below, a 1H light-attack spam no longer locks him. His self-stagger after a blast (Enderal's Psionic Push
  stagger) stays: his own rite, the opening by design. Unverified.**
- Malphas: three blessed pillars (`AncientTempleSmallPillar`, scale 2.2, 8 hits) 320 units out and
  `ZFW_LB_AbPillarWard` (+600 armor, +60 magic resistance) while one stands; every 25 s with a pillar left he blesses
  one (light burst) and mends 12%, 22% if the player is more than 600 units away. **Malphas' Blight (2026-12-08 night,
  curator: "When fighting Malphas have all player healing reduced by 60%"): from his `Begin` to his `Finish` the player
  carries `ZFW_LB_AbMalphasBlight 0x4322` (`Blight`): its effect `0x4320` applies hidden perk `ZFW_LB_BlightPerk 0x431F`
  through `PerkToApply` (Mod Incoming Spell Magnitude x0.4 on any spell, potion or enchantment with `MagicRestoreHealth
  01CEB0`, `MagicAlchFortifyHealth 065A31` or `MagicAlchRestoreHealth 042503` on an effect - `EPMagic_SpellHasKeyword` reads
  the effects' keywords. 01CEB0: EGO's Light Magic heals (`RestoreHealthFFSelf`), Apocalypse's, Triumvirate's, FS's Elixirs,
  EGO's Heal Aura regen; 065A31: **Enderal's Life Potions** (`AlchFortifyHealth 03EAF3`, a timed +Health, the caches' potions -
  it carries neither of the other two); 042503: `Genesungstrank` / `Medicine` / food / Goodberry **and Ambrosia**
  (`_00E_AlchReduceArcaneFever` carries it: its fever relief is cut too; sparing it would need EGO's `XionAmbrosia 002C9C`
  as an AND-not condition, i.e. EGO as a master - not done). Not reached: heals that are pure script (Magic Patches' Healing
  Aura percentages, Prophecy's Druidcraft unless its copy kept the keyword), set bonuses and the keyword-less mod heals
  (Ordinator's, Triumvirate's Cleric aura / Spirit of the Sun / Fylgja totems, Apocalypse's Oblivion Unbound, Zen Traits'
  beacon)) and `ZFW_LB_BlightRegen 0x4321` HealRateMult -60; `ZFW_LB_BlightEffect.psc` only takes the spell off itself
  outside the run; no shader (a blood membrane for a whole fight reads as bleeding), banner `malphas_blight` + the active
  effect are the tell. Unverified.**
`Finish` (death, the run's end, the stone's next wave) kills and deletes minions, deletes nodes, drops the ward.

**Blessings - removed 2026-12-08 night** (curator: "remove the buffs the lightborn give you after killing them"): `WaveCleared`
no longer calls the deleted `GrantBlessing`; `RemoveBlessings` runs at `StartRun`, `EndRun` and on a load outside a run, so an
older save's blessing goes; the seven spells and `ZFW_LB_Blessings` stay in the plugin for that, and the Remembrance check in
`ProcessDeaths` is harmless. What they were (`ZFW_LB_Bless<name>`, abilities on the player, all removed in `EndRun`): Tyr's Resolve (armor 300,
Health 150); Esara's Remembrance (every kill restores 15% Health: `ProcessDeaths` on the marker effect); Morala's Word
(Mana regen +150%, Mana 100); Irlanda's Scales (fire/frost/shock 50, magic 25); Saldrin's Insight (Stamina 100, Stamina
regen +100%, speed +10%); Erodan's Fire (weapon speed +15%, melee damage 15, absorb 15%); Malphas' Guard
(Health/Mana/Stamina 200, armor 100, reflect 15%).

**Voice.** Six topics on the arena quest (now `Priority: 80`, so its combat lines beat the voice types' generic
ones): `ZFW_LB_Arrive` / `ZFW_LB_Wounded` are Misc Idle topics the script `Say`s with GLOB `ZFW_LB_SayGate` at 1 / 2
(their INFOs condition on it, so idle chatter never picks them); Attack, PowerAttack, Taunt and Death are Combat
topics the engine plays; every INFO on `GetIsID`. The 56 lines (8 a Lightborn, the dead-gods tone the curator
asked for) are in [`FogWoodLightbornLines.md`](FogWoodLightbornLines.md) (generated by
`tools/03 --set lightborn --markdown`); recordings install with `tools/03 --set lightborn --src <folder>` into each
Lightborn's voice-type folder. Canon: the seven are those of Enderal's book `_00E_BookThePath03Open` - Tyr the
father of the gods (Inodan), Irlanda judgment (Arazeal), Saldrin knowledge and progress (Qyra), Morala language and
commerce (Kilé), Esara memories (the halls on Inodan), Erodan wisdom and old rites (Nehrim), Malphas the guardian
(Enderal); the book's sexes decide the armour sets (Esara, Morala and Irlanda the Sovereign set, the rest the
Tyrant). The first build's Eon, Cuthbert, Qyra and Lethani were renamed the same day at the curator's request
("lore friendly"); nothing else moved, kinds and FormIDs are the same.

Open: the Wabbajack side (an Include rule for `Dark Hierophant Magic - Enderal cleaned plugin (Zenderal)` like
Iron Golem's; the armour and Dark Hierophant downloads are Nexus files). Unverified in game: every part.

### The rush (2026-11-28)

Curator: "Can we give the Lightborn the ability to Rush forward like Whirlwind Sprint in Skyrim? I want them to feel
like Gods with inhuman speed and strength." Whirlwind Sprint itself is gone from Enderal's `Skyrim.esm` (no SHOU, SPEL,
MGEF or FX record carries the name; only its fire sound `MAGShoutSprintFire 044681` survives), and the engine's sprint
would be the player's anyway, so the rush is the script's (`ZFW_LightbornScript.RushTick`, every tick after the kind's
own tick, `RUSH_FIRST` 3 s after the landing and then every `RUSH_EVERY` 8 s at most). A god in combat with a living
target (`GetCombatTarget`), not bleeding out, sitting, in a kill move or already rushing:

- **The melee gods** (Tyr, Irlanda, Saldrin, Erodan, Malphas): a target `RUSH_MIN` 300 to `RUSH_MAX` 1600 away, in
  sight when it is the player (`HasLOS` only answers with the player on one end). `Rush`: `SetRestrained(True)` so the
  AI cannot fight the move, `RushCue` (the sprint shout's sound, the gold `ManifestShader`, Enderal's dust burst
  `_00E_FXDustExplosion 0EEFB1` where it stood), `RUSH_WINDUP` 0.25 s, alpha `RUSH_ALPHA` 0.3, `TranslateTo` the point
  `RUSH_STOP` 110 short of the target at `RUSH_SPEED` 4000 units a second (0.12-0.6 s), then **`MoveTo(target, -u * 110)`
  on the target's current bearing** - the translation's end is never trusted (the manifest's lesson), facing it, alpha
  back, unrestrained, `RushLand` (dust + High Hrothgar's pushback gust `0A3DBE`); if the target is still within
  `RUSH_SHOCK_RANGE` 220, `ZFW_LB_RushShock` (`0x42F8`, a 0.5 stagger) is cast on it, and the god is sent
  `attackPowerStartForward`. `ZFW: <god> rushes N units in T s, lands D from <target>` in the log.
- **Morala** (a mage) rushes from `RUSH_MAGE_FROM` 800+ to `RUSH_MAGE_STOP` 400, her casting range; no shock, no swing.
- **Esara** (the archer) rushes AWAY: a target within `RUSH_FLEE_FROM` 280 sends her `RUSH_FLEE_TO` 700 out on the
  line away from it, onto the centre of that lattice cell (`Arena.CellCentre`: tools/01 puts the trunks on the
  vertices, a centre is 128 clear of every tree), sideways instead when that leaves the wood (`Arena.BOUND` - 400),
  the ground there from `GroundZ` (Prophecy's `ZP_Aim.GroundBelow` from a placed `XMarkerHeading`, the lantern posts'
  pattern); `SetPosition` at the end, facing the target. `ZFW: Esara leaps N units away` in the log.

The doubles never rush (no script on their record): another tell for the true Saldrin. Unverified in game.

### Bosses (2026-11-28)

Curator, the same hour: "make sure you tag the Lightborn as Bosses with Boss health bars." Two things:

- **TrueHUD's boss bar** is not a keyword. TrueHUD.dll recognises bosses from `[BossRecognition]` sections in every
  `.ini` under `SKSE/Plugins/TrueHUD/` (`Race =`, `NPC =`, `LocRefType =` lines, plugin file + local FormID; the list
  ships two `TrueHUD_base.ini` copies, Enderal SE - TrueHUD's listing Enderal's bosses). tools/07 now writes
  `src/FogWood/data/SKSE/Plugins/TrueHUD/TrueHUD_ZenderalFogWood.ini` with the seven NPC records (`0x4220`-`0x4226`;
  the double left out), shipped through the manifest's `files` and deployed into Patch Collection beside the esp.
- **`ActorTypeBoss 090CA9`** on the seven NPC records (`BOSS_KYWD` in tools/07's `npc()`): the list's boss tag. Enemy
  Threat (ticked in Ultra) distributes its ZET_BossPerk + ZET_BossAbility by that keyword: half damage taken, x1.3
  dealt, 3x Chocolate Poise poise, a 5 s stagger lockout after each stagger; its enrage checks the arena faction and
  stays out. The x1.3 would have undone the curator's two balance calls, so our own multipliers divide by it
  (`BOSS_DEALT`): `LB_DAMAGE_MULT` 1.0 -> 0.77 and the temper perk 0.25 -> 0.192, totals unchanged (a power attack
  still about 200 before armor at Adept, spells at 25%). The halved incoming damage and the poise are left as the boss
  package: the gods take twice as long to kill. With Enemy Threat unticked they would deal 23% less and die as before.

Unverified in game: the bar, the perk's arrival (check `po3_SpellPerkItemDistributor.log` for the two boss lines
reaching 98 bases, 91 + 7) and the totals.

## The god rises out of the ground, and nothing knocks it down (2026-11-28)

Curator, with a 30 s recording (14:42:15-14:42:45): "Tyr does not rise from the ground like Nocturnal, also make all the
Lightborn knockdown immune as it causes issues."

**The rise.** The recording starts 5 s after Tyr's landing (log 14:42:10), so the first sentence is the emergence
watched live: the shape faded in 160 units above the vertex and drifted down over 3.5 s, with Nocturnal's Enter clip -
which lifts the body out of her pool, from below the actor's origin into a hover above it - playing in mid-air inside
the fog: a descent from the sky, the rise lost. SureAI's own `Levitate` only puts the Father on his marker and sends the
two idles. Now the origin is set on the vertex itself (`MoveTo(spot)` before `Enable`, again after the set-up, with
`SetAngle` to the player), so the clip's pool is the earth: the body starts under the terrain and rises up through it,
half-seen, inside the beam. The settle (lowest foot read once `MANIFEST_ENTER_CLIP` has run, translated down by it less a
standing foot, `MoveTo(spot)` + `IdleForceDefaultState` inside the burst) is unchanged; `MANIFEST_HEIGHT` and
`MANIFEST_DESCENT` are gone. New log line 0.5 s into the clip: `ZFW: the shape rises out of the ground: lowest foot <z>
over the vertex` - expected well below 0; `hovers with its feet` / `landed` follow as before. How deep the clip starts
the body is not measured offline (the offset lives in the bone tracks, no extracted root motion); if the head shows at
the start, the fade-in and the fog cover it, and the trace says how deep it was.

**The knockdown.** Frames 22-30 s of the recording: Tyr is blasted off his feet at a trunk (airborne at 14:42:37), the
log's `Tyr rushes 358 units in 0.12 s, lands 85 from Lionel` fires at 14:42:38 on the ragdoll - `RushTick` checked
bleedout, sitting, kill move and combat state, not the knock state - and the rush's `MoveTo` lays the body down at the
player's feet, where it stays to the end of the clip (health 2530/3055 throughout; the next rush, 14:42:56, moved him
again). A moved ragdoll never got its `GetUpBegin`. Two fixes:

1. **The seven are on races the engine never knocks down.** `NoKnockdowns` is a RACE flag (atronachs, dragon priests,
   centurions, mammoths, skeletons, wisps, Enderal's Father's Shadow and golems carry it); there is no per-actor switch,
   and a Traits template hands each god its face AND its race at load, so a record's own `Race:` is not enough.
   `tools/07` now copies the WINNING record of each race the seven faces use (`RACE_WINNERS`: EGO 2.1 Compatibility for
   `013748`, DS Unique Races for `013744` / `013743` / `067CD8`) verbatim as `ZFW_LB_Race_<original>` `0x42F9`-`0x42FC`,
   drops `Playable`, adds `NoKnockdowns` and sets `ArmorRace` = DefaultRace `000019`: the primary race (RNAM) of all 31
   Dread Sovereign addons (read out of `[FB] Dread Sovereign Armor.esp`) and of the vanilla skin addons, so the armor
   and the body fit the copy through the parent race; head data, tint masks and presets are the original's, so the
   template's facegen reads the same. Every reference is asserted Skyrim.esm / Update.esm / FS (Fog Wood masters no
   EGO). FLST `ZFW_LB_Races 0x42FD` maps kind -> copy; `SpawnLightborn` calls `SetRace` on the placed, still disabled
   actor (`LightbornRace`, by FormID, no quest property), the way Prophecy's Starling ride does on the player; each
   record's `Race:` names the copy too (the double keeps its template's race). Built plugin checked: RACE DATA flags
   carry `0x400000`, Playable off, RNAM `000019`. **Never reuse the five IDs: `SetRace` marks the base changed, so a
   save keeps each god's base on its copy.** Not covered: paralysis (another mechanism; Clockwork Thunder's stun only
   takes enemies below the player's level). The record-level alternative (drop Traits, copy the face data, ship facegen
   head + tint files under our FormIDs, the Pathless Hand's way) was not needed; a DLL hook on the knockdown not wanted.
2. **No rush and no shadow step from a ragdoll:** `RushTick` and Erodan's `ShadowStep` trigger also ask PO3's
   `GetActorKnockState(self) == 0` (0 = on its feet) - the belt to those braces, should a knockdown ever land.

Unverified in game. To check: the `rises out of the ground` line and the head coming up through the grass inside the
beam; Seismic Stomp or an explosion on a Lightborn neither staggers (since 2026-12-08 night, below) nor ragdolls; `ZFW: <god>
rushes` never while down.

**Stagger immunity (2026-12-08 night, curator: "make all the Ligthborn stagger immune").** Two records on all seven NPC records
(`npc()`; Saldrin's doubles keep staggering: not Lightborn, the player's targets): hidden perk `ZFW_LB_NoStagger 0x431A`, Mod
Incoming Stagger x0 - Chocolate Poise Reforged sets every hit's vanilla stagger to 0 and multiplies its poise damage by the
target's entry point 33, so no hit, bash, power attack or FHR parry breaks a god's poise (Enemy Threat's x1/3 and lockout x0
multiply into it) - and constant ability `ZFW_LB_AbNoStagger 0x431C` whose effect `0x431B` carries Prophecy's `ZP_StaggerLockout
000B4C`: Prophecy's ten Stagger-archetype effects and EGO's power-attack `XionStagger` (Enemy Threat's override) refuse a target
with an active effect carrying it (`HasMagicEffectKeyword == 0`, the 5 s lockout rule made permanent). **Fog Wood masters
`Zenderal - Prophecy.esp` for the keyword** (RecordData.yaml; Prophecy loads at 448, Fog Wood at 502 in Ultra and co-op). Not
covered: a Stagger-archetype effect from a mod that does not check the keyword (none known in the list's player kit; the rush
shock and Esara's rewind break are on the player; Erodan's blast staggers himself by design). Unverified.

**Second look (2026-11-29, the curator's 3:06 recording of 16:37, Tyr's whole fight; "there's still issues with Tyr's
entrance / spawn and how he acts").** The rise was there and nobody saw it: the log read the lowest foot at -152 half a
second into the Enter clip and the hover at +51 at 5 s, but the frames show a half-transparent figure already standing
at ground height 1 s after the events and only then floating up. Nocturnal's clip lifts the body out of the pool in its
FIRST second, and that second fell inside `Enable(True)`'s fade-in plus the `SetAlpha(0.5, True)` fade - the actor was
near-invisible exactly while it came up through the grass. Now the actor is placed hidden (`SetAlpha(0.0)` around an
`Enable(False)`, a short `Is3DLoaded` wait), set down and turned before the events, and `SetAlpha(MANIFEST_ALPHA, False)`
follows the events at once, the body already under the ground; `MANIFEST_ALPHA` 0.65 (0.5 was too faint in the fog). A
0.25 s foot trace through the first 2.5 s replaces the single reading, so the next log gives the clip's curve. Nine
seconds then passed between "landed" and "fights" (16:38:11 -> :20): the Papyrus thread was starved - another session's
Pathless Hand build of that afternoon logs five `PH_JobsQuest.Ensure` errors every 11 s plus `Restock` ones; not the
Fog Wood's, but every `Wait` in the emergence stretches under it (the fog closed 5 s after `ManifestBegin` was called).

How he acted: Tyr sheathed the hammer to cast (Railbolt, Flare Storm, Diamond Wall in his spell list; hammer-on-back
and hands-up frames at 0:36-0:41, 1:12, 1:53), backed off to casting range and parked there - all three `ZFW Left:`
traces put him at 290-330 units - and only the rush (which needs 300+) brought him in every 15-25 s for one blow. A
melee boss whose AI holds hand spells is a reluctant caster, whatever the style's melee weight (3 : 1). So **his AI
learns no spell** (`ai_spells=False` in `LIGHTBORN`; the gear block writes no `Learn` for him) and the script throws
his bolt: `bolt=('KittySpellPack02.esl', 0x804, FB_CHAIN)` -> generated `LightbornBolt(kind)` (`SpellOf`, Enderal's
chain lightning without the pack) -> `ZFW_LightbornScript.BoltTick`: `BOLT_FIRST` 5 s after the landing, then every
`BOLT_EVERY` 9 s at a target `BOLT_MIN` 160 - `BOLT_MAX` 1400 away and in sight, a `BOLT_TELL` 0.8 s gold flare, then
`Bolt.Cast(self, target)` with the hammer in hand (Esara's drag and Erodan's blast are cast the same way; the spell
temper perk still applies, it is the caster's). Log: `ZFW: Tyr throws Railbolt at <target> (<d> away)`. Flare Storm
and Diamond Wall are gone from him. The other six keep their AI spells (Morala, Saldrin and Malphas are casters by
design; Irlanda and Erodan may want the same treatment once Tyr reads right). Not seen in the clip: a knockdown (he
was never flat; a crouched frame at 2:32 is a 2H block), the armor stayed on and the face was his after the race
change. Unverified in game. To check: the figure coming up through the grass inside the beam from under the ground;
`throws Railbolt` lines with the hammer never sheathed; whether he now stays on the player between rushes.

**Third look (2026-11-29, the curator's 50 s recording of 16:15, wave 5 again; "all the light goes away once the
lightborn spawn in, lets keep the woods lit up when fighting Lightborn" and "Tyr now does nothing but hold his fists
up").** The rise shows now: the foot trace reads `-187 -147 -103 -65 -30 0 21 34 43 48` over the clip's first 2.5 s,
and the frames at 0.5 and 1.5 s have the golden figure half in the ground, then standing in the beam (small at 750
units). **The light:** waves 1-4 ran in tiers 0-3, a pale grey wood with the lantern in view; the manifest weather
(tier 7's colours, fog 900) came in accelerated at the fog's closing, and after the landing `RestoreDarkness` put tier 4
back with `SetActive(True, False)` - the weather's own pace, minutes - so the 30 s of fight on the recording sat in the
dark murk, the beam and the god's own light gone with the landing. Fixed two ways: a Lightborn wave is tier 0, the
wood's own light (`ApplyDarkness` via `LightbornWave`), and the restore is accelerated (`SetActive(True, True)`, the
same call `ManifestBegin` uses, which closed the fog within ~3 s on the recording). The manifest weather itself keeps
tier 7's colours: the emergence is "from the darkness", 12 s of it. **"Fists up" (the curator's correction, same day: "the hammer was in the hand but Tyr didn't do anything and treated the
idle animation as raised unarmed fists", and no pistol was used - the first reading here, a two-handed block against a
pistol, was wrong on both counts):** his animation graph was in the unarmed stance with the hammer in his hand, so the
raised-fists idle, fist jabs and fist power attacks played with the hammer stuck out of the right fist (frames at 24,
41, 49 s), no rush (inside `RUSH_MIN`) and no bolt (inside `BOLT_MIN`). `LightbornGear` equips the weapons while the
actor is still disabled - no 3D, no graph - and the engine writes the graph's `iRightHandType` / `iLeftHandType` on an
equip made with the 3D there; on every earlier recording his AI's own spell-and-hammer swapping re-equipped the hammer
with the 3D loaded and hid it, and the morning's `ai_spells=False` took that away. **`ZFW_ArenaQuest.SyncHands`** (after
the `Is3DLoaded` wait, before the idles; also on Saldrin's doubles): each hand's weapon, and a shield, taken off and put
back (`UnequipItemEx` / `EquipItemEx`), the graph's two hand types logged before and after (`ZFW: Tyr hands synced:
right <weapon> graph type 0 -> 6 ...`; warhammer = 6); the `has landed and fights` line now carries the two types,
the weapon and `IsWeaponDrawn`, and if the right hand still reads 0 with a weapon equipped the sync runs again followed
by `SheatheWeapon` / `DrawWeapon`. A `0 -> 6` in the first line is the proof of the mechanism; a `6 -> 6` means the
graph had the type all along and the cause is elsewhere (the Nocturnal idles or `IdleForceDefaultState`, which the
landing line would then show). `ZFW_LightbornScript.PressTick` (same day, built on the wrong reading) stays as a
backstop: a melee god (not Esara, not Morala) on its feet, weapon out, in combat, its target within `PRESS_RANGE` 200
and no swing of its own for `PRESS_IDLE` 3 s (`OnAnimationEvent` on `weaponSwing` / `weaponLeftSwing` / `HitFrame`)
sends `blockStop` if `IsBlocking`, then `attackPowerStartForward` (`PRESS_POWER` 35%) or `attackStart`; log `ZFW: Tyr
presses the attack (...)`. The `Cannot cast from None to Int[]` / `Cannot create an array into a non-array variable`
errors every 10 s in that log are the Pathless Hand's `PH_JobsQuest.Ensure`, not the Fog Wood's. Records unchanged;
both pex in Patch Collection. Unverified in game. To check: `hands synced ... 0 -> 6` and a right hand of 6 at the
landing; the 2H draw, idle and swings; the wood staying pale through the god's fight and the murk lifting within
seconds of the landing.

**Fourth look (2026-11-29, the curator's 4:08 recording of 17:39, wave 15 Morala; "the 3rd Lightborn is overpowered
the healing is too aggressive with the Spore Growths. 1) only triggers the Spore Growths once every 25% health 2) Make
the Spore Growths actually disappear when interacted with / hit with melee / spell 3) make the Spore Growths glow").**
The recording's notification strip: `Morala plants a growth` every 18 s from the landing, up to four standing at once,
`Spore Growth: 5 more` ... `1 more` on each (the hits did register, and `The growth withers.` followed the sixth), and
the log's `Left` traces put her at 3380 / 3430 / 3352 Health over 46 s of fight: four growths at 1% a second each
out-healed the player. The growths read as pale grey-white clusters: the ACTI's mesh is Enderal's NQ07 copy of
Blackreach's tiny mushroom (byte for byte vanilla's, read out of `E - Meshes.bsa`), whose caps are a glow shader at
emissive cyan x 2 - luminous in Blackreach's dark, washed out in the pale fog (the FS static
`_00E_FS_NQ07_AuroraMushrooms_01` swaps in Enderal's mushroom02 textures; our ACTI never did). Three changes:
(1) `MoralaTick(now, pct)`: a planting once per `GROWTH_AT` 0.25 of Health lost (`Calls` 1 / 2 / 3 below 75 / 50 /
25%, one planting a tick), `PlantGrowths` = `GROWTH_COUNT` 3 growths `GROWTH_FROM`-`GROWTH_TO` 180-320 from her on
bearings 120 degrees apart; the 18 s timer and the cap of four are gone; the heal per standing growth is unchanged
(`GROWTH_HEAL` 0.02 of base a tick). (2) Each growth is raised with 1 hit: any hit from outside the arena faction
breaks it; `ZFW_LB_NodeScript.OnActivate` breaks it on a touch (the ACTI's `ActivateTextOverride` reads "Tear out");
`Break` bursts and tells the owner, `Remove` takes the node and its glow (the owner's `Finish` calls it on the ones
still standing); hits and breaks are traced (`ZFW: Spore Growth broken by ...` / `torn out by ...`). `Raise` also
sets every node on the ground under it (`ZP_Aim.GroundBelow` from 300 above, the lantern posts' way; it had used the
god's own height) and takes a bearing and a glow light. (3) LIGH `ZFW_LB_GrowthLight 0x42FE` (`MANIFEST_COLORS['Morala']`
`#60E080`, Pulse, 360) placed 40 above each growth, and `tools/08-build-growth-mesh.py`: the mesh's three shader
blocks' emissive colour set to that green and the caps' multiple 2 -> 4 (halo 1.21 -> 1.5, crystal stalk 0.5 -> 1.0),
a byte patch located from the NIF header's block table (every field read back against the vanilla value first;
PyNifly reads the result, never writes it), written to Patch Collection as `meshes\Zenderal\FogWood\SporeGrowth.nif`,
the ACTI's model. Regenerated 02 -> 07 (diff: the Growth ACTI, the quest's `GrowthLight` property, the new LIGH),
deserialized, three pex recompiled (the first compile failed on locals named `x` / `y` / `z` in `Raise`: the
CLAUDE.md trap), all in Patch Collection. Unverified in game. To check: `ZFW: Morala plants 3 growths at 7N% Health
(planting 1)` and the two later plantings, none before 75%; a growth gone at one hit and at an activation; the green
on the growths and the ground round them in the fog; her Health no longer climbing between plantings once the
growths are cut.

**Same evening, 19:08: "she just infinitely heals now, I don't see any Spores either".** The log: a session of five
minutes, Save95 of 17:43:21 loaded (made at the end of the 17:39 recording, mid-fight; `Variable NextGrowth ... loaded
from save not found` is the only Fog Wood line), under a minute of fight, no `Morala plants` line, no ground ray in
`ZenProphecyRage.log`. So nothing was planted: the loaded Morala stood above 75% (3352-3430 of 3430 through the 17:39
fight) and the quarters rule is right not to plant; what healed her was her AI - Boon VI and Flash Heal were in her
spell list from the first build, and with growths every 18 s nobody had told them apart (the 17:39 frames have her
gold heal bursts throughout). Her AI holds no healing spell now (`spells` minus the two `SKY` entries in tools/07);
a Morala loaded from an older save keeps what `Learn` gave her, so the Lightborn script's first tick calls the generated
`LightbornUnlearn(kind, actor)` (a kind's `unlearn` list; `Unlearn` = `RemoveSpell` if `HasSpell`, traced `ZFW: Morala
unlearns Boon`). The mesh is not cleared: no growth was raised in that session, so nothing says whether
`SporeGrowth.nif` shows; `PlantGrowths` now waits 0.5 s and logs each growth's position, `Is3DLoaded`, enabled state
and distance to the player and to Morala (`ZFW: growth ... 3D True ...`): a `3D False` with the growth in reach would
be the mesh. **Ability banners (same message: "when a Spore spawns have the large text appear to notify the player,
like the wave text, do the same for other Lightborn abilities").** The wave text is a quest objective shown with
`SetObjectiveDisplayed(..., True, True)`; every Lightborn ability now has an objective of its own (`OBJ_ABILITY0` 100 +
n, from `ABILITY_BANNERS` in tools/07, 22 texts: Tyr's three formations, the standard falling and the time bend;
Esara's drag, rewind, rewind broken / returned, the mark; Morala's planting; Irlanda's three judgements; Saldrin's
doubles and memories; Erodan's step and spent moment; Malphas' pillars raised, the last pillar falling, the two
blessings), shown by the generated `AbilityBanner(key)` through `ShowAbility`: displayed beside the wave's objective
and hidden when the next banner of either kind shows (`ShownAbility`; `ShowBanner` and `HideBanner` hide it too).
The `Debug.Notification` calls are gone except the hit counters on pillars and standards and "A growth withers".
Unverified in game. To check: `ZFW: Morala unlearns ...` twice on a loaded save; her Health falling under steady
hits with no gold bursts; the large text at each ability; the `growth ... 3D` lines.

**19:25, the same save again: "she still just infinitely heals", "is it absorb health on hit from her weapon?", "I can't
even deal enough damage to remove 5% of her health".** The log: `ZFW: Morala unlearns Flash Heal` (Boon she did not
have), nothing else in a minute. Her gear is clean: the Dread Sovereign plugin parsed record by record has no
enchantment on the Soulbinder Sword or on any of her twelve armour pieces (none in the whole plugin), and her four
Triumvirate spells (Parasitic Growth = bleed + poison + a goodberry on the target, Impenetrable Grove, Bramble Growth,
Fissure) heal nobody; the race copy regenerates 0.1% a second. What the 17:39 recording's notification strip shows is
the answer: from about 130 s into that fight to its end, 110 s, no `Spore Growth: N more`, no `withers` and no `Morala
plants` - the old cap of four was full, so four growths stood on her books unhit, left behind where she had planted
them before her rushes (800-1450 units at a time); Save95 was made at that moment and carries them, and `AliveNodes`
counted them on every tick of both loads: 2% of her Health a second, more than the player's hits took off through
Enemy Threat's halving. Three changes, script only: (1) `AuditNodes` on a Lightborn's first tick (a saved `Audited`
flag, so once per instance: an older build's instance has it unset) logs every node still on the books - what, where,
`Is3DLoaded`, enabled, deleted, distance to the player - and removes Morala's (`Remove`); a Morala of this build has
none at her first tick. (2) The growths are planted round THE PLAYER (`Raise(..., akAround)`), 180-320 out, so her
rushes cannot strand them: the player can always see and reach them. (3) `GROWTH_HEAL` 0.02 -> 0.01 a tick (0.5% a
second a growth, 1.5% for a full planting; the curator: "the healing is too aggressive"). Also a `ZFW: Morala Health
X (+-Y this tick), N growths standing, planting K of 3, P%` line every tick and a `ZFW: Morala hit by ... Health X`
line at most once a second, so the next log gives her heal and damage rates directly. Only
`ZFW_LightbornScript.pex` rebuilt (no record changed), in Patch Collection. Unverified in game. To check: four
`node i: Spore Growth ... removed at the audit` lines on loading Save95; then her Health falling tick by tick; growths
appearing round the player below 75% and their `3D True`.

**19:40, the same save: "only saw 1 Spore spawn at 75% and it spawned on top of her".** The log settles the whole
chain: the audit removed four old growths (1447-2643 units from the player: the stranded ones), her Health then fell
steadily (the heals are gone), the first planting at 70% raised three growths - and within the same second two were
`broken by None with [Form FF00117D]` (a hazard on the ground: no actor behind the hit) and the third `by None with
[Explosion 000225AF]`, our own burst from the first break (`ExplosionIllusionMassiveLight01`, radius 5333), one of them
248 from the player and 258 from Morala (what the curator saw). The second and third plantings `plants 0 growths`:
`Raise` only ever appended to the eight-slot `Nodes` array, the save's four old slots plus the first planting's three
filled it, and nothing could be raised again (an old bug: every god lost its nodes after eight raises). Rebuilt to the
curator's design of the same message: **four growths 150-260 round HER**, a quarter of a circle apart; a **10 s window**
(`GROWTH_WINDOW`; the tick re-registers to land on the deadline) after which any growth still standing feeds her **25%
of her base Health** at once and the rest wither (`GrowthsFeed`, banner "The growths feed Morala. She mends a quarter
of her wounds."); all four torn out in time = "The last growth withers. Morala's harvest fails." (`NodeBroken`); the
per-tick heal is gone. `ZFW_LB_NodeScript.Counts` takes only hits with an actor behind them (the player, a follower, a
summon), so hazards and explosions - ours included - no longer break a node; `Raise` takes the first free slot
(`FreeNodeSlot`). **Her attack** ("her spell she shoots also seems pretty weak" - her Triumvirate spells are tiny at
NPC power and the temper perk leaves spells at the player 25%): MGEF `ZFW_LB_SporeBurst 0x42FF` = Enderal's Myrad poison
ball `_00E_VoiceMyradPoisonBall 149754` (aimed projectile 149753 + explosion 0A036F, PoisonResist) copied under the
Mechanic keyword, SPEL `ZFW_LB_SporeBolt 0x4300` (35 poison a second for 2 s, 70 in all, untempered) as her `bolt`: the
script throws it every `BOLT_EVERY` 9 s at 160-1400 units with the gold tell, her AI's casts go on. **Wood elementals**
("have her attack more and summon spriggans periodically" - "wood elementals"): quest property `WoodElemental` =
`_26E_ForestElemental 11AAC6` (Enderal's "Wood Elemental", level 26, EGO's record wins), `Summon`ed two at a time
(`GROVE_COUNT`) 8 s after the landing and every 25 s (`GROVE_EVERY`) while fewer than four of her minions live
(`GROVE_MAX`), at 1.5x Health, with the banner "Morala calls wood elementals from the grove."; `Finish` kills them with
her. Regenerated 02 -> 07 (the two spell records, the quest property, three objectives), deserialized, three pex
recompiled, all in Patch Collection. Unverified in game. To check: `plants 4 growths` round her with four `3D True`
lines; the window: `growths feed Morala: Health A -> B` when left, `all torn out in time` when cleared; `throws Spore
Burst` lines and the green poison ball; `calls 2 wood elementals` and the elementals fighting beside her.

**20:06-20:36, the whole run on the same save; "the spores could do with being a little more spread out (not all next to
each other)"; a crash fighting Irlanda.** The log of the 20:06 session has the new Morala working end to end: the audit
removed the save's four growths, `calls 2 wood elementals` every 25 s, `plants 4 growths` at 73%, 48% and 22% (every one
`3D TRUE`, 158-449 from her), the first planting fed her (`2 growths feed Morala: Health 2519 -> 3376`), the second and
third were `all torn out in time`. The 150-260 ring put neighbours ~280 apart; now `GROWTH_FROM`-`GROWTH_TO` 280-420
and each bearing jittered by up to `GROWTH_JITTER` 25 degrees. **The crash** (`crash-2026-11-29-20-36-38`, render thread,
`EXCEPTION_ACCESS_VIOLATION` reading a garbage pointer in `BSBatchRenderer`'s pass under Community Shaders' LightLimitFix
`BSBatchRenderer_RenderPassImmediately`): the shape being drawn was `Flash03` of `Lightpower\HolyBoltProj.nif`, the 3D of
Prophecy's `ZP_Holy_LightshaftScatterProj 0xA4B` in the Fog Wood cell - the light shafts `ZP_Holy_LightshaftActivator_WrathoftheHeavens
0xA44` scatters when Wrath of the Heavens `0xA43` lands, one of Irlanda's AI spells (the Papyrus log has her pressing and
rushing the player at 40-190 units for the three minutes before). The same shape as Tyr's two wave-5 crashes (Chaos
Furnace's hazard-spawn particles, 2026-11-20; mechanism open, Community Shaders on both stacks), and the same remedy:
Wrath of the Heavens leaves her kit (Enderal's Fireball `_54E_SpellFireBall_NPC` stands in), and `LightbornUnlearn` takes
it off an Irlanda loaded from an older save. Her Hallowed Flare (the sorcery punishment, `PlayerSinned`), Sun Shards,
Consecrate Dead and Holy Shield scatter nothing and stay. Regenerated 02 -> 07, deserialized, two pex recompiled, in
Patch Collection. Unverified in game. To check: four growths visibly apart; `Irlanda unlearns Wrath of the Heavens` on
the loaded save; no further render crash on her wave (a crash with another Lightpower mesh in the log would make it the
mesh family, not one spell).

**The stone's beacon (same evening: "Make the Fog wood Stone have a beacon of Light coming from it so its easy to find
within the darkness and fog").** The manifest beam (`ZFW_LB_Beam`, Argent Verdict's sky beam: Kittytail's Absolution strips
pulled 1024 down from the origin) stands on the exit stone `0x961` at `BEACON_SCALE` 1.6 - its top `MANIFEST_BEAM_LENGTH`
x 1.6 above the stone, the strips down to the ground - with the new LIGH `ZFW_StoneBeaconLight 0x4301` (warm white, radius
2000, steady) 300 above it, for the whole run: `PlaceStoneBeacon` at `StartRun` and on every tick (it re-places whichever
of the two is gone: disabled, deleted or never placed, so a save made mid-run and a cell purge both heal), `ClearStoneBeacon`
dooms both at `EndRun` beside the lanterns. The stone's placed ref reaches the script as the quest property `WoodStone`
(tools/07 `patch_quest`; `StoneAnchor` is the retired Vyn marker). Regenerated 02 -> 07, deserialized, `ZFW_ArenaQuest`
recompiled, in Patch Collection. Unverified in game. To check: the beam over the stone from the entry and from the far
side of the wood in the deepest tiers; `ZFW: the stone's beacon stands at (0, 320, 48)` once per run (and once more after
a load if the refs were lost); the beam gone after the run ends.

**Malphas loses Ordinance of Light (2026-12-05).** The Necromancers' Zen threw Dark Hierophant's Ordinance of Light
(`000821:Ghostlight.esl`) in his stage 2 and the game crashed on the render thread (`crash-2026-12-05-12-33-57`,
`SkyrimSE.exe+15603A7`, a garbage current-shader pointer) drawing its dome explosion `_BL_ExpMegaDome 000849`
(`Light\LightDomeMegaExplosion.nif`, placed by its dome activator 5.96 s after the cast) under Community Shaders'
LightLimitFix pass: this family's fourth spell, and a Lightpower mesh again (Irlanda's light shafts were
`Lightpower\HolyBoltProj.nif`). Malphas learned the same spell: it is out of his `spells` and in his `unlearn`, so a
save-loaded Malphas drops it at his first tick. Regenerated 02 -> 07, `ZFW_ArenaQuest` recompiled (RaceMenu's
`NiOverride`/`CharGen` sources come from `RaceMenu.bsa`, IED's from its mod folder), in Patch Collection. Unverified
in game.

## The stone's audit (2026-12-07)

Curator: "waves are getting stuck again even after calling enemies to the stone, make sure the stone checks for left over
enemies and teleports them close to the stone and if non left standing forces next wave". No log of the stuck wave survived
(the day's four Papyrus logs are a new character's prologue), so the stone's call now settles the question itself. `GatherAll`
moves every living spawn and minion to the ring as before, waits `GATHER_SETTLE` 1.5 s, and runs `AuditSpawns("after the
gather", stone)` over every spawn still on the books: the dead are left to `ProcessDeaths`; a **deleted** one leaves the books;
a **disabled** one is enabled; one at **0 Health that will not die** is `KillEssential`ed; one **more than 740 from the stone
or without 3D** is moved onto the ring once more (1 s, combat restarted), and if it still has **no 3D beside the stone** it is
gone from the world: `Doom`ed and off the books. Each one taken off is traced with its distance, disabled state, Health and
z. Then `TraceSpawns("at the stone")` logs what stands, and with **nothing standing `ForceNextWave`** ends the wave through
the same `WaveCleared` the tick uses (blessing, banner, caches, corpse wipe) and brings the next in `FORCED_WAVE_DELAY` 3 s
("Nothing stands in the fog. The next wave comes."); otherwise "The fog brings N to the stone." The stall path
(`GatherLastFew`, no kill for 60 s) runs the same audit without a stone.

**"Its users that are reporting dead waves with nothing spawning"** (same day) points past stragglers at the loop itself,
and the code has the hole: a save made mid-run keeps the quest's real-time stamps and flags from the old session, and
`Utility.GetCurrentRealTime()` restarts at 0 every launch (the CLAUDE.md trap). A save during a Lightborn's emergence keeps
`Manifesting` true with `ManifestStarted` on the old clock, so `now - ManifestStarted` is negative and the 120 s timeout
never elapses: every tick returns early, no wave is cleared or spawned, and the stone's call (`GatherAsked`) is never read.
A save inside `StartRun` / `EndRun` keeps `Busy` true: the tick and the stone both return at once. A save between waves keeps
`NextWaveAt` minutes ahead on the new clock. `OnGameLoaded` had reset only `InTick`; now, when a run is loaded, it clears
`Busy` and `TickStarted`, restamps `ManifestStarted` (the emergence gets its timeout afresh, then the loop takes over),
pulls a stale `NextWaveAt` to `NEXT_WAVE_DELAY`, resets `LastKillAt` / `LastGatherAt` / `CorpseWipeAt`, and logs `ZFW: loaded
mid-run: wave N, active B, manifesting B, gather asked B, K on the books; the clocks are rebased`. `ProcessDeaths` also enables
any living spawn found disabled (a spawn an error or a save left disabled stood invisible and never died). The compile needs
RaceMenu's Papyrus sources, which its current version ships only inside `RaceMenu.bsa`: extracted to `papyrus-source/racemenu/`
(gitignored) and that folder is the import path now. Script only; `ZFW_ArenaQuest.pex` in Patch Collection. Unverified in
game. To check: a save made during a Lightborn's rise, reloaded, with the `loaded mid-run` line and the next wave coming;
on a stuck wave, the stone's call, then `N of M spawns stand at the stone after the audit`, the `off the books` lines naming
what was wrong, and either the ring filled or the wave forced on.

## The users' dead waves on a fresh run (2026-12-07 evening)

Curator: "the waves not spawning feedback from other users ... on a fresh run". Not the reload case above, then. What
was checked, so nobody checks it again: the shipped **Patch Collection 2.7.1** (Nexus 1128, uploaded 2026-12-07 14:28Z,
reinstalled here 14:53) carries the same `Zenderal - Fog Wood.esp` and the same scripts as the live copy except
`ZFW_ArenaQuest.pex`, which is commit 9a4517fb's (everything up to the beacon; the morning's audit came after the
upload). The entry, spawn and cache markers are persistent refs in the worldspace's persistent cell and the quest's
`SpawnMarkers` / `CacheMarkers` / `EntryMarker` / `Themes` / `Tier*` property values have not changed since the first commit
(8c356d31, 2026-11-07); every later property was *added* (a new property is filled from the plugin on load; only a changed
value is kept by a save). The Rogue's "Take me" path runs `StartRun` with no `QUEST_VERSION` restart check (only the stone's
`OnActivate` has one, and the Vyn stone is gone), but nothing a stale instance captured decides the spawning. No script
mutates a theme FormList. `SpawnWave` itself places on persistent markers from the tier's lists, in the same cells the
grid loads, and `WatchFar` pulls every spawn farther than 1800 to the player after 5 ticks, so a wave that was placed
cannot stay out of sight. Co-op was looked at too: patch 0012 removes a *disabled* temporary actor server-wide, and the
arena places every spawn disabled first; but Skyrim Together's `DiscoveryService::VisitForms` only discovers actors in
the high process list **with 3D**, so a disabled placement is never requested from the server and the rule cannot fire on
a fresh spawn (the shipped co-op exe is the 0012 build, md5 634a9977). **Users' installs write a Papyrus log**: the shipped
profile `Enderal.ini` has `bEnableLogging=1` / `bEnableTrace=1`, so a reporter's `Documents\My Games\Skyrim Special
Edition\Logs\Script\Papyrus.0.log` (OneDrive variant possible) is the evidence to ask for, with whether they play the
co-op profile.

**The one machine-dependent hole, closed.** `OnUpdate`'s takeover after `TICK_TIMEOUT` (30 s) was written for a tick that
died; a *slow* `SpawnWave` outlasts it too: 20-30 placements of ~12 latent calls each take ~5-8 s here and 30 s+ on a slow
machine (Papyrus runs per real frame; frame generation does not help it), and the takeover tick saw no active wave,
`NextWaveAt` passed, and started `SpawnWave(Wave + 1)` on top of the running one: the second overwrote `Spawned[i]` from
slot 0, so the first wave's actors stayed alive and off the books, `Wave` jumped, and whatever was listed decided the
clear. `Placing` is now set for the whole of `SpawnWave` (cleared on every exit) and the tick starts no wave while it is
up; `PLACE_TIMEOUT` 120 s takes a placing thread for dead. Reset in `StartRun`, `EndRun` and `OnGameLoaded`.

**Evidence for the next report.** The run's first line is `ZFW: run started: script build <BUILD>, co-op plugin <bool>,
dev plugin <bool>, N spawn markers, N cache markers, tier 1 themes N, in the wood <bool>, N slots` (`BUILD` is a constant
stamped per script build: `2026-12-07c` now). Every horde wave logs `ZFW: wave N: placed P of C <theme> (regulars R, elites
E, bosses B) in S s`, a marker/base that placed nothing is logged (budgeted), and a wave that placed nothing, or found no
theme, shows **"The fog brought nothing: wave N ... Report this on the Discord with your Papyrus log."** The stone's
activation during a run first shows and logs a status line (`RunStatus`): `Wave N: L listed, D loaded, X disabled, nearest
U; next wave in S s / a god emerges (S s) / placing (S s)`, with `active`, `busy`, `in tick` and `gather asked` in the log
line, so a screenshot of the stone's menu carries the state even without a log. And `ProcessDeaths` counts the living
with 3D (`LoadedCount`): a wave with spawns on the books and **none loaded for 20 s** is traced (`TraceSpawns("unloaded")`),
brought to the player and audited (`GatherLastFew(alive, True)`), whatever its size (the stall path needed 3 or fewer).

**ForceRefTo after Enable.** The 40 spawn aliases are `Optional` only, without *Allow Disabled*, and `SpawnWave` forced each
spawn into its alias while the actor was still disabled; the CK's rule is that an alias without that flag does not take a
disabled reference, so the alias (its sandbox `PackageData`, its `OnHit` evidence) very likely never filled - which would
be why no `ZFW hit:` line was ever seen. The force now follows `Enable()`. The Lightborn's force (slot 1, while disabled)
is left as it was, deliberately: a package the god never had is not a change to make blind. Script only;
`ZFW_ArenaQuest.pex` in Patch Collection. Unverified in game.

## The wipe worker: a cleared wave whose next never came (2026-12-07 night)

Two reports the same evening narrowed the users' dead waves: GreaseLord ("I was fighting spiders the both times this
occurred, the pc wasn't doing anything in particular since the wave had ended, and yes i did get a pop up saying i cleared
it") and a second player on a Vatyr wave. So the wave CLEARED (`WaveCleared` ran: popup, blessing, banner) and the next
never came, with the player idle. Between a clear and the next placement the tick does nothing but wipe: `DeleteDoomed` at
its head, `ClearCorpses` (Disable each listed corpse, `SweepCorpses` over every dead arena actor in the wood) at
`CorpseWipeAt`, then `ClearDrops` (Disable + Delete each old drop) and `SweepGround` (Disable + Delete every loose item,
ammo, soul gem and potion within 6000) right before `SpawnWave`, which places the lantern post first. Every one of those
is a latent call on a reference, and a latent call that never returns (a ref the engine is tearing down, a corpse the
Dismembering Framework is rebuilding, a drop in a cell the player left) hangs its Papyrus thread for good. The
`TICK_TIMEOUT` takeover then starts a fresh tick, which walks the same arrays and re-enters the same call on the same ref.
The loop was dead with only "a tick did not finish in 30 s" lines in the log; the stone's call could not help because
`AuditSpawns` leaves the dead to `ProcessDeaths`. The theme is coincidental (spider dismembering is shelved; DF has no
spider data).

The tick no longer waits on any Disable or Delete. `ClearCorpses` hands the listed corpses to `ToWipe` and `StartWipe`
sends a mod event to the quest itself (`ZFW_Wipe` -> `OnWipe`), which runs on its own thread: Disable each handed corpse
(`Doom`), wait 1 s, `DeleteDoomed`, `SweepCorpses`, and, when the tick asked for a new wave (`DropsAsked` / `GroundAsked`),
`ClearDrops` + `SweepGround` beside the placing. `StartWipe(0)` runs every tick, so whatever any path `Doom`ed or `DoomRef`ed
is deleted by the worker too; `EndRun` still wipes synchronously (`ClearCorpses(True)`). Past `WIPE_TIMEOUT` 30 s the tick
abandons the worker (its thread stays hung, nothing waits on it) and logs the step and ref it was on.

Every step records what it acts on: `TickStep` / `TickRef` on the tick (beacon, GatherAll, ProcessDeaths, GiveDrops,
watch, WaveCleared, GatherLastFew, PlaceLanterns, placing with the marker, SpawnWave) and `WipeStep` / `WipeRef` on the
worker (disable, delete, sweep corpses, drops, ground). A takeover now logs `ZFW: a tick did not finish in 30 s at <step>
on <ref> (wave N); the loop takes over, and that is never touched again`, shows "The fog stumbled (<step>) and goes
on." on screen, and `RememberHung` blacklists that ref (or the ref-less step, the lantern post) for the run: `IsHung` is
checked before every GiveDrops, watcher, gather, audit, Doom, Delete and sweep on that ref, so the next tick cannot
re-enter the same call. The stone's status line adds `wiping (<step>, S s)` and `N hung`. `BUILD` 2026-12-07d. Script
only; `ZFW_ArenaQuest.pex` in Patch Collection. Unverified in game. To check: a run's log with `wipe asked` / `wipe done`
pairs after each clear, no `did not finish` line, and, if one appears, the step and ref it names and the wave going on.
What to ask a reporter for: all four `Papyrus.*.log` files (they rotate per launch) and whether they play co-op.

## The god rose out of a chest (2026-12-07 night)

Curator, mid-run: "make sure random chests don't spawn on top of where the Lightborn appear. my current run all of them
are rising from a chest. it looks awful". `ManifestSpot` picked the Lightborn's vertex among the 40 cache markers and the
12 spawn markers (the one most in front of the player, 350-900 units out) without looking at `CacheUsed`, and
`PlaceChests` puts a Fogbound Cache exactly on a cache marker: 6 at the start and 3 after every boss wave, kept for the
run, so by wave 35 some 27 of the 40 markers carry one and almost every pick in range did. Now a cache marker whose
`CacheUsed` entry is set is skipped (the chest sits on it; lantern posts stand on lattice cell centres, 128 clear of
every vertex, and need no check), and the pick is traced: `ZFW: manifest spot <ref> at N units, K cache markers with
chests skipped`. Chests placed later (after the god's wave is cleared) may land where it stood: it has moved on by then.
Script `BUILD` 2026-12-07f. Unverified in game.

## No all-frost hordes: the Crystal Spectres are elites (2026-12-07 night)

Curator: "we should never have every enemy doing frost damage as it completely just removes the players stamina, remove
Crystal Spectres from the waves, you have maybe 1 or 2 as elites never an entire horde of them". The tier-4 Spirits theme
was that horde: regulars Ancestral Spirit (WispRace: EGO's record casts `NPCWispVolley`, frost + slow, and EGO's WispRace
bites `crWispMelee`, frost) and the L20/L30 Crystal Ghosts (`_20E`/`_30E_Kristallgeist`, IceWraithRace, whose power
bites carry `crIceWraithBite`: Health + Stamina), with the L40 Crystal Ghost as elite and boss. Every frost hit in
Enderal drains Stamina as well, so a 20-30 pack of them left the player unable to attack or dodge.

- **Spirits now:** regulars two Conjured Guardians (`_25E_SkelettGhost 107183`, SkeletonRace, melee; EGO's winning
  record keeps the vanilla race) to one Ancestral Spirit `0B631B` (the one frost kind, a third of the pack); elites the
  L40 Crystal Ghost `150190`, **capped at 2**; boss the revenant Monk ghost 02 `141FF0` (EGO: Ice Spike + reanimation, a
  single caster). The L30/L40 guardian ghosts (`_30E`/`_40E_SkelettGhost`) would have fitted tier 4 better, but Lost
  Ones Revised re-races them onto `mihailancientskeletons.esp`'s race, which `tools/02` refuses (Enemy Density's horde
  crashes); the L25 guardian is the strongest vanilla-race one.
- **The cap:** a theme FormList's optional **[5]** entry is a GlobalVariable; `SpawnWave` reads it after `MAX_ELITES`
  and before the `count - 1` clamp (`theme.GetSize() > 5`, so the 24 other lists are unchanged). `ZFW_EliteCapTwo 0x83D`
  = 2 is written by `tools/02` (`ID_ELITE_CAPS`), and `ELITE_CAP = {'Spirits': 2, 'RestlessSpirits': 2}` appends it: the
  Restless Spirits' elite is the Monk ghost 01 `141FEE` (EGO: `NPCIceStorm`, frost area), so up to 5 of them at wave 13+
  was the same trouble in a smaller pack. Script `BUILD` 2026-12-07g.
- **Checked and left alone** (every regular's own and race abilities and race attack spells read, winning records
  included): the Snow Wolves' `AbFrostCreature` is `AbResistFrost` alone (EGO's record; their bites are plain), the Ice
  Bears have no ability at all, the Spiders' Frost Crawler elite bites a frost *slow* with no frost damage, the Elemental
  Wolf is fire. No other theme has a frost regular.

Deployed into Patch Collection (the watcher, `deploy12.log`). Unverified in game.

## Boss music on the Lightborn waves (2026-11-21)

The curator: "can we add boss music and which enderal music would you recommend?" Enderal has one boss theme of its
own: **"Prophet (Epic Battle Theme)"** (`_00E_Battle_Epic_Prophet 0951F5`), the only track of
`_00E_Music_Combat_Epic 0951F7`, which SureAI's MQ08, MQ11a, MQ13c and MQ16 scripts `Add()` for their set-piece fights,
and whose scripted twin `_00E_Music_Combat_Epic_NoCond 046F7B` sits in `_00E_MUS_AllCombatSoundtracks`. 2.1's bosses
(Ash Widow, Yogosh, the dragon, Oorbaya) still carry `_00E_CombatSoundtrackScript` pointing at it, but that script is
gone from 2.1's BSAs, so outside the main quest the theme is never heard: it is fresh for the gods, and its title is
the player. Considered and left as alternatives (all shipped by the game, so a one-line swap of `LB_MUSIC_TRACK` in
`tools/07`): "The Black Guardian" (`02F7B7`, MQ17's final boss: the heaviest, but its type plays once and it spoils
the ending), "Battle of the Fleshless" (`02E2C3:FS`, Tharaêl's fight), "Bone Hunter (dark combat)" (`0B6E26`, the
undead flavour) and "Bloodthirst" (`043343`, FS's own Rhalâta arena music `_00E_FS_NQR01_ArenaBattleMusic` - the
natural pick if the ordinary waves ever get music of their own; today they play the generic combat music, or the
wood's atmosphere under No Combat Music).

Mechanism: MUSC `ZFW_LB_Music 0x42F2` is `_00E_Music_Combat_Epic_NoCond`'s record (AbruptTransition, CycleTracks,
DucksCurrentTrack, DuckingDecibel 30, FadeDuration 6, priority 23 - above the generic combat music's 65 / No Combat
Music's 100, the Dead Forest atmosphere's 95 and Combat_Epic's own 56) on the Prophet track's unconditional copy
`_00E_Battle_Epic_Prophet_NoCond 046F7A` (the generic combat type's `0951F5` carries `IsInCombat` on the player, and the
god emerges out of combat: on it the theme would have waited for the landing; SureAI's `_NoCond` twins exist for exactly
this); the quest script holds it as `LightbornMusic`. `BossMusic(True)` in `SpawnLightborn` right before `ManifestBegin`, so the theme cuts in as the
fog closes, ~9 s before the god lands; `BossMusic(False)` at the top of `LightbornCleanup` (the god's death in `Tick`,
every `EndRun`), in `ManifestAborted`, at `StartRun`, and when a load finds the run over. A load mid-fight takes the
type off and puts it back once (`OnGameLoaded`: the engine's music stack is not trusted across a load). `BossMusicOn`
keeps the add and the remove balanced; `Remove()` on a type not on the stack is harmless. Log: `ZFW: boss music on` /
`off`. SureAI's own pattern (`MusicType.Add()` / `Remove()` from quest scripts, e.g. `_00E_MQ08_QuestFunctions`).
Unverified in game.

The ordinary waves (curator, same day: "Yes, add it"): MUSC `ZFW_LB_MusicWave 0x42F3` is FS's own arena type
`_00E_FS_NQR01_ArenaBattleMusic 043BC7` (AbruptTransition, CycleTracks, priority 25, FadeDuration 0) on
`_00E_Battle_Regular_Bloodthirst 043343`, the track the Rhalâta arena fights play. `RunMusic(True)` once the player has
arrived in the wood (`StartRun`, after the fade-in), `RunMusic(False)` at `EndRun` and at `StartRun`; a load mid-run
takes it off and puts it back once, below the boss type. The track keeps its own `IsInCombat` condition, so it plays
through the fights and the wood's Dead Forest atmosphere returns in the 8 s between waves; under a Lightborn the boss
type's priority 23 outranks it and Prophet plays, Bloodthirst returning when the god dies. Log: `ZFW: run music on` /
`off`. Unverified in game.

**The curator's own tracks (2026-12-07):** "add this as the normal wave music" (AuraSound's "Hidden Place", 104 s) and
"I changed the music I want for lightborn" (Synthezx's "Tension Bow", 134 s; a Helvv Kryd "Holy Wars" file was named first
and withdrawn minutes later), both Motion Array under the curator's licence, never committed. `tools/07` writes MUST
`ZFW_LB_WaveTrack 0x4303` / `ZFW_LB_BossTrack 0x4304` (single tracks on `data\Music\Zenderal\FogWood\ZFW_LB_WaveMusic.xwm` /
`ZFW_LB_BossMusic.xwm`, the shape of the Prophet `_NoCond` track: no condition) and points `ZFW_LB_MusicWave` / `ZFW_LB_Music`
at them; the types' flags, priorities and the script are unchanged. **The wave track has no IsInCombat condition**, so
unlike Bloodthirst it plays through the gaps between waves too (the curator asked for "the normal wave music", not fight
music; the Dead Forest atmosphere is heard only before the arrival and after the end). `tools/09-install-music.py` encodes
the wavs (Necromancers `tools/09`'s chain: ends trimmed at -60 dBFS with 5 / 50 ms fades so the cycle's restart has no
gap, gain to a loudest-quarter RMS target, tanh soft clip past 0.6, lookahead limiter at -2.5 dBFS, 16-bit TPDF dither,
xwmaencode 192 kbps, decoded back and asserted under full scale) into Patch Collection. Measured: Hidden Place -14.3 ->
-13.1 dBFS (target -12, +2.3 dB; the limiter took the rest), Tension Bow -12.9 -> -11.9 dBFS (target -9.5, +3.4 dB; the
track is mastered near full scale, so the limiter worked on 62% of it and the target was out of reach without pumping);
Enderal's Bloodthirst / Prophet sit at -15.2 / -15.3, Zen's intense loops at -8.8. Both files in Patch Collection
(`Music\Zenderal\FogWood\`), plugin rebuilt and deployed there. Unverified in game. To check: the run music from the
arrival, Tension Bow cutting in as a god manifests and Hidden Place back at its death; whether the boss track wants more
level (`--boss-db`) or the wave track the old in-combat gate.

**A theme per god and a second run track (same night).** Curator: "Keep it playing" (the run music through the gaps),
"lets make the lightborn each have their own theme song" (six more Synthezx wavs) and "add this as another song to cycle
for normal waves" (AuraSound's "Bones"). `tools/07` writes MUST `ZFW_LB_Track_<god>` `0x4306`–`0x430B` + MUSC
`ZFW_LB_Music_<god>` `0x430C`–`0x4311` for kinds 1–6 (Tyr keeps `ZFW_LB_BossTrack` / `ZFW_LB_Music` on Tension Bow) and
FLST `ZFW_LB_MusicTypes 0x4312` in kind order; `BossMusic(True, aiKind)` takes the god's type from the list by FormID
(`LightbornTheme`, no quest property, `LightbornMusic` the fallback), remembers it in `BossTheme` and takes the same one
off at the death / the run's end / the load-time re-add. The run's type cycles `ZFW_LB_WaveTrack` and `ZFW_LB_WaveTrack2
0x4305` ("Bones", 126 s) in order. Which wav is whose is `tools/07`'s `THEMES`, picked by character and by measure (a
tempo comb on the spectral flux; `tools/09` reads the table): Tyr Tension Bow (~160 BPM, the pick made when the gods
shared a theme, the first god met), Esara the archer Unbroken Bow (~140), Morala's grove the slowest and quietest piece
Arco Adagio, Irlanda's judgement Burning Strings (~140), Saldrin's doubles Iron Arpeggio (the longest, a pattern repeating
itself), Erodan's wind Iron Storm (half-time ~70, the heaviest), Malphas last Broken Bow (the fastest, ~194); the curator
approved the mapping the same night ("Mapping stands"). One line each to change. `tools/09` now takes `--music-dir` and encodes all nine (or `--only`); every theme lands at -11.5 to -11.9 dBFS
loudest-quarter RMS (the -9.5 target is out of reach for pieces mastered near full scale; the limiter worked on 42–67% of
each), Bones at -12.8 (it was already at -11.7 and came down 0.3 dB). Script `BUILD` 2026-12-07e, plugin and pex in Patch
Collection. Unverified in game. To check: `ZFW: boss music on: <type> (Lightborn N)` naming a different type per god,
the second run track after Hidden Place's end, and whether the god themes want more level. A third run track followed the
same night ("add this one for the standard fogwood waves on rotation with the others"): `ZFW_LB_WaveTrack3 0x4313` on AuraSound's
"Hide and Seek" (115 s, -12.7 dBFS); the run's tracks are lists in `tools/07` (`ID_LB_WAVE_TRACKS`, `LB_WAVE_FILES`, `WAVE_WAVS`, a
wav path under `--music-dir`), so a fourth is one entry in each.

## Postmortem: wave 10 skipped to 11 over Esara (2026-11-20)

The curator: "when I cleared wave 10 and the Lightborn spawned it skipped and went straight to wave 11". The log:
`wave 10: Lightborn 1 (Esara) manifests` at 21:06:54, `the fog closes` 16 s later, `the shape descended from z 30.8 to
32.0 (ground 32.0)` at 21:07:28, and at 21:07:47 **`wave 11: Esara has landed and fights`**. Two faults:

- **The emergence outlasted the tick guard.** `SpawnLightborn` runs inside `Tick()`; `WaveActive` was set only at the
  landing. The manifestation is ~9 s by design but took 53 s under that wave's Papyrus load, longer than
  `TICK_TIMEOUT` (30 s), so `OnUpdate` decided the tick had died, ran `Tick()` again, found no active wave and
  `NextWaveAt` long passed, and called `SpawnWave(11)`: a whole wave 11 horde on top of Esara, and `Wave` read 11 by the
  time she landed. Fix: a `Manifesting` flag from the banner to the landing (cleared on abort, run start and run end,
  and after `MANIFEST_TIMEOUT` 120 s as a safety); `Tick()` runs its leave/immortal/bleedout checks and then returns
  while it is up, so nothing clears, gathers or spawns until the god fights.
- **The shape fell before it could float down.** The lift (`MoveTo` + `MANIFEST_HEIGHT`) came before `Enable(True)`
  (latent, it waits for the fade), the shader, the idles and four more calls; a restrained actor still falls, so under
  load it reached the ground before `TranslateTo` began (Tyr's two emergences started from 71-75 up, Esara's from 0).
  Fix: lifted again right before the descent.

Unverified.
## Postmortem: the crash at Tyr's landing (2026-11-20)

The curator's first wave 5 ("I crashed when Tyr spawned"). `crash-2026-11-20-19-06-28.log`: `EXCEPTION_ACCESS_VIOLATION`
at `SkyrimSE.exe+15619BC` (Address Library 107673 + 0x10C), `comiss xmm6, [r12+rcx*8+0x20]` with `rcx` = `0x3CBB6CBA9`
(a garbage index), on the rendering thread inside the batch renderer, called through Community Shaders' deferred hook
(`Deferred.cpp:691`). `RBX` is a `NiParticleSystem` named **`PCloud01D`**; `RSP+8` is a `BSTriShape` of the wood's own
placed mist (`FXMistLowSwirls01Long`, REFR `0x8200086C`, base `0B9456`), whose winning mesh (Particle Patch's) has no
particle system at all, so it is only what the batch was drawing next to the culprit. The Papyrus log's last lines are
`ZFW: wave 5: Tyr has landed and fights` and XPMSE's `OnObjectUnequipped` restyle on the Lightborn, both at 19:06:28,
the crash second.

**Where `PCloud01D` lives:** in none of the 34,798 meshes in `Skyrim - Meshes0/1.bsa` and `E - Meshes.bsa`, and among
the list's 41,052 loose meshes only in **Lightning VFX Edit** (`ImpactShock02.nif`, `ImpactShock02Explo.nif`,
`ImpactShock03.nif`, `LightningMassBolt03.nif`) and **Summoning Portals VFX Edit** (`MAGINVBanish.nif`,
`SummonBanishHandFX01.nif`, `SummonCommandHandFX01.nif`). Tyr's Railbolt (`_K02_LightningRailSpell 000804:KittySpellPack02`)
uses the vanilla shock impact data set `059ED9`, which is those impact meshes. So the renderer was drawing a shock
impact (or a summon hand effect) whose particle data was no longer valid.

**Timeline of the landing second** (`Disable(True)` is latent, it returns when the fade is done): descended 19:06:19,
`MoveTo` + `IdleNocturnal_Exit`, 1.5 s, `SetAlpha(1.0, True)`, `SetRestrained(False)`, two bursts placed on him, the
manifest sound (unbound, see below) at 19:06:21, `ManifestEnd`: beam fade + `Delete()` (~19:06:24), light fade +
`Delete()` (~19:06:27), `RestoreDarkness`, `StartCombat` 19:06:28 - and his combat AI's first gear change the same second.

**Cause open.** Three candidates, none proven: (a) a shock impact's particle system attached to a node that went away in
that second (his gear swap at combat start, the fade-in's end, IED's weapon re-hang: the same shape as the 2026-11-07
`0FDDB2D` corpse crash); (b) Kittytail's Railbolt on Lightning VFX Edit's impact meshes under Community Shaders'
particle pass, a combination only Tyr produces in this list; (c) our own `Disable(True)` + `Delete()` in one call on
the beam and light. Shipped with the next test: **(1)** manifest beam, light and mist swirls go through `DoomRef`
(disable now, fading; `Delete()` on a later tick's `DeleteDoomed`), the rule `Doom()` already follows for bodies;
**(2)** a 1 s settle after the bursts and `ManifestEnd` before `StartCombat`; **(3)** `ManifestSound` is the SOUN
`NPCDragonPriestCoffinAppearxxxxxxxx 02095F` (a `Sound` property refused the SNDR `03F869`: "is not the right type",
and `Play()` aborted on None; `tools/07`); **(4)** `PlaceLanterns` rebuilds `Lanterns` when an older save has none
("Cannot cast from None to ObjectReference[]" at 19:06:03). Unverified.

**Second crash, same evening (20:17:05, "crashed again on Tyr as soon as he cast a spell"; the curator: "I assume was
Chaos Furnace"):** the same instruction at the same address, this time with `RBX` = `NiParticleSystem "particleSparks"`
and `RSP+8` = `NiParticleSystem "ParticlesAddA"`, both in **`KittySpellPack02\ElementalMasteryStormHazardSpawnExp.nif`**,
the explosion `_K02_ElementalStormExpSpawn 000845:KittySpellPack02.esl` (`FE016845` in that session) that **Chaos Furnace**
(`_K02_ElementalStormSpell 00082F`) spawns its hazard with. Both crashes were his first cast of the fight; the first one's
shock impact fits the hazard's fire/frost/shock ticks. The mesh's blocks look ordinary (five particle systems of 120-600
max vertices under a `NiBillboardNode`, mesh emitters, strip system; `scratchpad/nif_blocks.py`), so the mechanism stays
open (Community Shaders' deferred particle pass is on both stacks). **Chaos Furnace is out of Tyr's kit** (`tools/07`:
Enderal's chain lightning `_54E_SpellChainLightning_NPC 00DB7E` stands in; his Flare Storm, Diamond Splash and Railbolt
stay). Found on the way: every `FB_*` fallback the gear block names is an **FS-defined** record (`00DB7E`, `00DBB2`,
`00DB6A`, `00DB96`, `00DB76`, `00F4FD` all carry the `Enderal - Forgotten Stories.esm` suffix), but `tools/07` wrote the
fallback's file as `Skyrim.esm`, so no fallback could ever resolve; the generated `Learn(...)` lines now name FS (`FSF`).
Nothing in the list
gives the player that spell (Prophecy's Sorcerer tree grants Frost Spires and Wildfire from the pack, not it), so no one
else can cast it. Unverified.

**Cheap repro for the curator** (dev mode on, in the wood, no Lightborn needed): `help Chaos 4` or `help Railbolt 4`,
`player.addspell <id>`, cast it at a goblin a few times. A Chaos Furnace crash with no Lightborn around pins it on the
spell's hazard explosion itself (then tell Kittytail; she allows patches); a Railbolt crash means the shock meshes too.

### Irlanda's Ward of Judgement (2026-12-08 evening)

Curator: "Irlanda make it so she has a reflect all damage mechanic when her ward is up, the ward last 10 seconds and
then goes on cooldown for 20 seconds". Records (`tools/07`, next free `0x4318`): SPEL `ZFW_LB_AbJudgementWard 0x4315`
(ability) + MGEF `ZFW_LB_JudgementWardFX 0x4316` (the vanilla ward's `HitEffectArt 018124`, FXPersist, no WardPower: the
look only) and the hidden PERK `ZFW_LB_ReflectAll 0x4317`, a marker read by the Rage DLL (1.20.0, JSON `reflect.perk`):
a weapon hit on a perk holder (hit processing, ID 38586) is dealt to its attacker with `DamageActorValue` and zeroed on the
holder; a hostile magic Health loss (`ValueModifierEffect::ModifyActorValue`, the poison-rule hook) is dealt to its
caster and skipped. So she takes nothing while it is up. `ZFW_LightbornScript.IrlandaTick` (Kind 3 had no tick before):
JUDGE_WARD_FIRST 8 s after the landing, up for JUDGE_WARD_SECONDS 10, then JUDGE_WARD_COOLDOWN 20, never raised in a rush or
in bleedout; banners `irlanda_ward` / `irlanda_ward_down`; perk and spell off at Finish. Quest properties `JudgementWard`
and `ReflectPerk`. The sins (ZFW_ArenaQuest) are untouched. 02 -> 07 rerun (only the quest's YAML changed), both scripts
recompiled (pex checked for the new strings), plugin + pex + DLL + JSON deployed into Patch Collection 20:09.
Unverified in game.
