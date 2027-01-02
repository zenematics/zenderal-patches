# Patches

The index of every patch in `src/`: one row each, one doc each. **Find a patch, then read its doc**; the *Current
summary* at the top of each doc is the short version, the rest is mechanism, history and postmortems.

- Which patch owns a contested record, what must load after what, and what to rerun: [`ownership.md`](ownership.md).
- FormIDs below are each patch's own block. "None" means overrides only, or no plugin. Check the doc (and the
  `formkey-check` skill) for the exact free and retired IDs before assigning one.
- New patch: add a row here and a doc with a *Current summary*. `CLAUDE.md` carries no per-patch text.
- "Generated" patches are rebuilt by the scripts in their `tools/` folder; never hand-edit their output.

| Patch | What it does | Ships | Block |
|---|---|---|---|
| [`ArmedLocomotionUnlock`](ArmedLocomotionUnlock.md) | TESTING: unlocks Motion Matching Locomotion 0.9.65's weapons-drawn mode on 1.7.104 | `ZenArmedLocomotionUnlock.dll` | none |
| [`DrawnLeanLimit`](DrawnLeanLimit.md) | TESTING: caps the forward lean of weapons-drawn motion matching | `ZenDrawnLeanLimit.dll` | none |
| [`DrawnSmoothing`](DrawnSmoothing.md) | TESTING: eases the player's third-person starts, stops and turns with a weapon drawn | `ZenDrawnSmoothing.dll` | none |
| [`RelentlessSwordPatreon`](RelentlessSwordPatreon.md) | Relentless, Zen's silver boss sword (1H and 2H, reforgeable); consecrates corpses it hits, empowers Smite | `Zenderal - Relentless Sword.esp` | `0x800–0x835` |
| [`MagicPatches`](MagicPatches.md) | All magic balance: costs and fever, schools, duplicates as ranks, which merchant sells what, weapon enchants, Healing Aura | `Zenderal - Magic Patches.esp` + 3 `.pex` + SPID ini | `0x800–0x819` |
| [`MasterTomesPatch`](MasterTomesPatch.md) | Fits the three Master Tomes quest mods to the list: shops, rewards, Isra's market door | `Zenderal - Master Tomes Patch.esp` | none |
| [`KataFixes`](KataFixes.md) | Merges the contested vendor chests; dedupes Kata spell packs | `Zenderal - Kata Fixes.esp` + `.pex` | none |
| [`SkipPrologue`](SkipPrologue.md) | One `MQ01.SetStage(130)` lands the player at Jespar's camp | `Zenderal - Skip The Prologue.esp` | `0x800–0x802` |
| [`FasterSprint`](FasterSprint.md) | Sprint +92%, drain -50% | `Zenderal - Faster Sprint.esp` | none |
| [`QuieterWaterfalls`](QuieterWaterfalls.md) | Waterfalls and the coast wind bed near Ark made quieter | `Zenderal - Quieter Waterfalls.esp` | none |
| [`QuieterFires`](QuieterFires.md) | 18 world fire loops made quieter | `Zenderal - Quieter Fires.esp` (in Patch Collection) | none |
| [`DynamicDodgeNoSway`](DynamicDodgeNoSway.md) | Attack-cancel dodges use the step dodge, not the sway | OAR `user.json` only | none |
| [`DynamicDodgeShotFix`](DynamicDodgeShotFix.md) | Re-parents `BowDodge` so it fires | `Zenderal - Dynamic Dodge Shot Fix.esp` | none |
| [`HalfStarlingDS`](HalfStarlingDS.md) | Restores per-race stats on `WoodElfRace 013749` | `Zenderal - Half Starling DS Races.esp` | none |
| [`RiverBush`](RiverBush.md) | 32 CK-placed bushes in Riverville | `Zenderal - RiverBush.esp` | `0x800–0x81F` |
| [`SettingsApplier`](SettingsApplier.md) | Re-applies save-based MCM settings once per save | `Zenderal - Settings Applier.esp` + `.pex` | `0x800` |
| [`FHRParryPoise`](FHRParryPoise.md) | FHR parry poise 20/5 → 60/40 so parries stagger | `Zenderal - FHR Parry Poise.esp` | none |
| [`ChocolatePoiseEnderal`](ChocolatePoiseEnderal.md) | Vanilla-EditorID reference items for CPR + NSF crash fix | `.esp` + `ZenCPRFactionFix.dll` | `0x800–0x808` |
| [`BrawlFixes`](BrawlFixes.md) | Brawls no longer break on magic/framework hits | two recompiled SureAI scripts | none |
| [`NpcPotions`](NpcPotions.md) | SPID potions to NPCs | `Zenderal - NPC Potions_DISTR.ini` | none |
| [`ControllerTweaks`](ControllerTweaks.md) | **Retired 2026-10-20** |  | none |
| [`OldTempleWeather`](OldTempleWeather.md) | Intro-beach weather under Obsidian (currently disabled with Obsidian) | `Zenderal - Old Temple Weather.esp` | none |
| [`BakaHeroMenu`](BakaHeroMenu.md) | **Retired 2026-10-14** |  | none |
| [`TrueHUDCombatIcons`](TrueHUDCombatIcons.md) | FHR status icons inside TrueHUD's info bar | `ZenTrueHUDCombatIcons.dll` | none |
| [`FrostAtronachSEFix`](FrostAtronachSEFix.md) | Black Ice Elementals: LE to SE meshes, plain lighting shader | converted meshes (not committed) | none |
| [`PrecisionLiftFix`](PrecisionLiftFix.md) | **Retired**: record of failed routes |  | none |
| [`PrecisionFork`](PrecisionFork.md) | Rebuilt Precision: floating ice elementals fixed; punches and blades reach short enemies | rebuilt `Precision.dll` | none |
| [`ZenTraitsFixes`](ZenTraitsFixes.md) | Ambrosia reduces Arcane Fever again; health potions no longer add fever twice | two recompiled scripts | none |
| [`LearningBooks`](LearningBooks.md) | **Retired 2026-10-14** with Leveling Redone |  | none |
| [`MCODirectionalPowerAttacks`](MCODirectionalPowerAttacks.md) | Side/back/sprint power attacks reach FHR's MCO animations | `.esp` | none |
| [`PrettyArmoryEGO`](PrettyArmoryEGO.md) | 153 Pretty Enderal Armory x EGO record merges | `Zenderal - Pretty Armory EGO Patch.esp` | none |
| [`ArkMyradPlatformFix`](ArkMyradPlatformFix.md) | Moves an FS marker off the Ark Myrad platform; FS-override postmortem | `Zenderal - Ark Myrad Platform Fix.esp` | none |
| [`ArkMarketTreeFix`](ArkMarketTreeFix.md) | Lowers a floating juniper an addon placed in Ark's market | `Zenderal - Ark Market Tree Fix.esp` | none |
| [`ArkBridgeOverhaulFixes`](ArkBridgeOverhaulFixes.md) | Ark Bridge Overhaul fallout: buried book, symbol, light, river edge | `Zenderal - Ark Bridge Overhaul Fixes.esp` | `0x800–0x817` |
| [`EppiRivervilleStatues`](EppiRivervilleStatues.md) | Moves a statue mod's bust with the desk EPPI moved | `Zenderal - EPPI Riverville Statues Patch.esp` | none |
| [`FeverDeathLatchFix`](FeverDeathLatchFix.md) | Clears the stuck `isdead` latch that blocks level-ups | recompiled `_00E_EPUpdateFunctions` | none |
| [`BlackLightWakeUpFix`](BlackLightWakeUpFix.md) | Black Light III: watchdog for the stuck post-dream black screen | recompiled `_00E_MQ12c_Functions` | none |
| [`MQ17GeneratorGunFix`](MQ17GeneratorGunFix.md) | Final boss: generators count musket and pistol hits | recompiled `_00E_MQ17_BossFight_GeneratorSC` | none |
| [`PrologueRopeFix`](PrologueRopeFix.md) | Prologue ship "Find a rope" (MQP02): watchdog for the frozen player | recompiled `_00E_MQP02_RopeSC` | none |
| [`CaliaCampDressFix`](CaliaCampDressFix.md) | The Black Stone: Calia is in her underwear when found wounded and dressed by the fire, not the other way round | recompiled `_00E_MQ11a_Functions` + `_00E_MQ11a_CaliaAliasScript` | none |
| [`PullThroughShadowsFix`](PullThroughShadowsFix.md) | Triumvirate's Pull Through Shadows moves its target reliably | recompiled `TVR_Pull_Script` | none |
| [`WerewolfComboFix`](WerewolfComboFix.md) | Werewolf form's left-right-left claw combo works again | Pandora patch `zwwcombo` (in Patch Collection) | none |
| [`TharaelKillMoveFix`](TharaelKillMoveFix.md) | Dark Corners of Our Mind: Tharaêl's kill move on Brother Sorrow plays and never leaves Letho standing | recompiled `_00E_FS_NQR05_Functions` | none |
| [`EventualityWeaponFix`](EventualityWeaponFix.md) | A Drop in an Ocean: no duplicate weapons from the player copy | recompiled `_00E_FS_NQ01_Functions` | none |
| [`MQ16YuslanKneelFix`](MQ16YuslanKneelFix.md) | The Shards of Order II: watchdog for Yuslan never kneeling | recompiled `_00E_MQ16_Functions` | none |
| [`HUDBannerFix`](HUDBannerFix.md) | Shout/talent banner no longer leaves a sliver on screen | generated `Interface/hudmenu.swf` (not committed) | none |
| [`UndeadCreaturesReplacerEGO`](UndeadCreaturesReplacerEGO.md) | UCR visuals on EGO's Lost One NPCs | `.esp` | none |
| [`EnderalTextureRestores`](EnderalTextureRestores.md) | Restores Enderal textures a Skyrim texture mod cut out | extracted textures (not committed) | none |
| [`PrettyFemaleMeshRestores`](PrettyFemaleMeshRestores.md) | **Retired 2026-11-11** | extracted meshes (not committed) | none |
| [`TerrainTextureSetFix`](TerrainTextureSetFix.md) | Drops normal maps from two TXST height slots (ENB streaks) | `Zenderal - Terrain Texture Set Fix.esp` | none |
| [`MissingParallaxHeights`](MissingParallaxHeights.md) | 289 missing parallax heights filled with flat grey | generated flat `_p` textures | none |
| [`ArkWallCurbFix`](ArkWallCurbFix.md) | Undoes SRP's parallax on Ark wall meshes | Enderal's original meshes (not committed) | none |
| [`ApocalypseNaviFix`](ApocalypseNaviFix.md) | Drops the `012FB4` NAVI that deleted a Forgotten Temple floor tile | rebuilt Apocalypse `.esp` (hotfix) | none |
| [`TriumvirateTomeFix`](TriumvirateTomeFix.md) | Merchants sell Adept+ Triumvirate tomes again (hotfix) | rebuilt Triumvirate `.esp` (hotfix, MO2 mod `Zenderal - Triumvirate Tome Fix`) | none |
| [`Prophecy`](Prophecy.md) | The Prophecy talent trees: 140 talents, points, menus, Rage/Darkness DLLs, Starling Power Armor | `Zenderal - Prophecy.esp` + scripts + Ordinator/Subclasses assets | `0x800–0xC56` (not ESL) |
| [`SorceryBladestaff`](SorceryBladestaff.md) | Dragon Age Staff Moveset as Sorcery's main talents, on the Arcane Bladestaff | MO2 mod `Zenderal - Sorcery Bladestaff` (generated OAR `user.json` + Payload Interpreter ini) + Prophecy records + script-only `NASC_Spell` fork (bladestaff swings cost 15% Stamina) | Prophecy `0xB95-0xB9C` |
| [`SorceryWand`](SorceryWand.md) | Hogwarts in Skyrim's wands balanced for Enderal (Glacius = a 50% slow, knockdowns = staggers, time stop = a 3 s slow, Sorcery-rung Mana costs, right-hand wands); the Sorcery tree's second implement to come | MO2 mod `Zenderal - Sorcery Wand` (generated: ESL patch over `Dovapotter.esp` + `ZP_WandSlowEffect.pex` + `ZP_WandBasicRegen.pex` + 32 OAR `user.json` + shadow PI ini + `ZenProphecyRage.wand.json`) | `0x800` |
| [`ShatterveilAE`](ShatterveilAE.md) | Shatterveil 1.3.1's DLL patched to load on 1.7.104 | patched `Shatterveil.dll` + generated `versionsvl-1-7-104-0.bin` (not committed) | none |
| [`ProphecyV2`](ProphecyV2.md) | A/B test: Prophecy as a walk-in sanctum | same `Zenderal - Prophecy.esp` (second archive) + sanctum | `0xC00–0xD37` (+ v1's) |
| [`ProphecyV3`](ProphecyV3.md) | A/B test: Prophecy as an SKSE Menu Framework constellation window | same `Zenderal - Prophecy.esp` (third archive) + `ZenProphecyUI.dll` | none (v1's) |
| [`MenuFrameworkFutura`](MenuFrameworkFutura.md) | SKSE Menu Framework windows in Futura | generated `SKSE/Plugins/Fonts/MainFont.ttf` (not committed) | none |
| [`ImprovedCameraSheatheFix`](ImprovedCameraSheatheFix.md) | Improved Camera byte patches: FOV, sheathe drop, head camera, prologue first person | `ZenICSheatheFix.dll` + ini | none |
| [`BlockReleaseFix`](BlockReleaseFix.md) | Ends stuck blocks; re-sends a weapon equip made in the inventory in first person | `ZenBlockReleaseFix.dll` | none |
| [`OCPASecondKey`](OCPASecondKey.md) | A second One Click Power Attack key (default RT 281) next to OCPA's own (Mouse 4) | `ZenOCPASecondKey.dll` + ini | none |
| [`CrossbowSprintSwap`](CrossbowSprintSwap.md) | Crossbows/muskets: Tactical Crossbow Movement's sprint only, Zodd's idle | OAR `user.json` + two copied clips | none |
| [`CrossbowDrawFix`](CrossbowDrawFix.md) | Resets the `kBowAttached` a cut-short crossbow draw leaves (no sprint/sheathe until a shot) | `ZenCrossbowDrawFix.dll` | none |
| [`HorseCloakFluffFix`](HorseCloakFluffFix.md) | Fluffworks fur trimmed under the Ark guard horses' barding | `.esp` + generated meshes | none |
| [`DintHairs`](DintHairs.md) | Hairs only, no wigs | rebuilt Dint999 hair plugins | none |
| [`GuardFalconer`](GuardFalconer.md) | Restores Falconer cuirass/helmet that Pretty Factions reverted | `Zenderal - Guard Falconer Patch.esp` | none |
| [`MoonsteelPretty`](MoonsteelPretty.md) | Points EGO's Moonsteel line back at Pretty's meshes | `.esp` + 2 loose meshes | none |
| [`FlintlockOverhaul`](FlintlockOverhaul.md) | Pistols use bullets and reload; musket aim-down-sights and ramrod reload clips | `.esp` + script + DAR recipes ESL + KID + icons | `0x800–0x81A` |
| [`FlameShot`](FlameShot.md) | Fire Arrow talent renamed Flame Shot; exploding musket balls | `Zenderal - Flame Shot.esp` + recompiled `_00E_A1_FireArrowSC` | `0x800–0x802` |
| [`DragonPriestStaffSwap`](DragonPriestStaffSwap.md) | Pretty's chain-lightning staff mesh on the Dragon Priest staff | loose meshes (not committed) | none |
| [`StaffDrawFix`](StaffDrawFix.md) | Staff draw plays again over Smooth Magic Casting's always-true equip | OAR submod with vanilla clips | none |
| [`LoopPistolAnims`](LoopPistolAnims.md) | Loop's pistol animations win over the staff movesets | OAR mod with Loop's clips (not committed) | none |
| [`IchorGooNoGlow`](IchorGooNoGlow.md) | JS Ichor puddles without haze and ENB light | generated meshes (not committed) | none |
| [`SilentPowerAttackGrunts`](SilentPowerAttackGrunts.md) | Female player power-attack yells silenced | 8 loose `.fuz` (not committed) | none |
| [`NoScreenFlashes`](NoScreenFlashes.md) | Full-screen blur and white flashes from enemy abilities and poison dropped | `Zenderal - No Screen Flashes.esp` | none |
| [`EnderalPairedAnims`](EnderalPairedAnims.md) | Enderal's 6 FNIS `pa`/`km` scenes (Calia MQ07b, hugs, kisses) re-added to Pandora's 0_master | Pandora-native patch `Pandora_Engine/mod/zpaired` | none |
| [`DBVOPlayerLipSync`](DBVOPlayerLipSync.md) | Player's mouth plays each DBVO line's real lip file; face reset after dialogue | `ZenDBVOLipSync.dll` + CCC `SD_user.ini` | none |
| [`DBVOSexDefaults`](DBVOSexDefaults.md) | Player voice silent until character creation, then male or female default; DBVO's menu tasks moved to SKSE's UI queue (dialogue crash) | `ZenDBVOSexDefaults.dll` + male/female JSON | none |
| [`DBVOTopicListGuard`](DBVOTopicListGuard.md) | Player voice line no longer plays twice: topic list stays away while DBVO speaks | `ZenDBVOTopicListGuard.dll` | none |
| [`CCCStandDown`](CCCStandDown.md) | CCC stays out of memory scenes and the prologue; prologue first person, race menu spot | `ZenCCCStandDown.dll` | none |
| [`GamepadCombos`](GamepadCombos.md) | Gamepad combo modifiers work | `ZenGamepadCombos.dll` | none |
| [`Fuse00ArmorRaces`](Fuse00ArmorRaces.md) | Adventurer armor on the 2.0 playable races (redundant on 2.1) | `Zenderal - Fuse00 Armor Races.esp` | none |
| [`EGO21Compat`](EGO21Compat.md) | Enderal 2.1's moved playable races reconciled with EGO; eating Sheer Cap / Whisperweed no longer paralyses the player | `Zenderal - EGO 2.1 Compatibility.esp` | none |
| [`GrassLightingFix`](GrassLightingFix.md) | 2.1.4's grass shadow-glow fix applied to the winning grass meshes | generated meshes (not committed) | none |
| [`TextureRename21Fix`](TextureRename21Fix.md) | 2.0 retextures copied to 2.1's renamed normal-map paths | generated textures (not committed) | none |
| [`SuraClaymoreFix`](SuraClaymoreFix.md) | Sura's duplicate Iron Claymore stock merged | `Zenderal - Sura Claymore Fix.esp` | none |
| [`RaySensePriority`](RaySensePriority.md) | RaySense cover and wall-lean animations win | OAR `user.json` only | none |
| [`ReversalShadow`](ReversalShadow.md) | Unique black-and-silver Priest's pistol that also casts Witch Bolt | `Zenderal - Reversal Shadow.esp` + generated meshes/texture | `0x800–0x808` |
| [`ClockworkThunder`](ClockworkThunder.md) | Unique Starling rifle: chain lightning, ring scope, sold by Yerai, whose workshop is locked until Apotheosis, Part I is done | `Zenderal - Clockwork Thunder.esp` + 4 `.pex` + generated mesh/textures + the curator's shot `.wav` (not committed), all in Patch Collection | `0x800–0x814` |
| [`StingAndRise`](StingAndRise.md) | Unique daggers Midnight Sting and Sunrise | `Zenderal - Sting and Rise.esp` + 2 `.pex` + 2 generated enchant-art meshes + Sting's own mesh + burst mesh + 7 gold textures (not committed), all in Patch Collection | `0x800–0x833` (`0x831` retired) |
| [`ArgentVerdict`](ArgentVerdict.md) | Unique silver great hammer that charges a Smite | `Zenderal - Argent Verdict.esp` + `.pex` + generated assets | `0x800–0x861` (many retired) |
| [`Caldera`](Caldera.md) | Unique lava-cracked mace that erupts on a full charge | `Zenderal - Caldera.esp` + 4 `.pex` + generated assets | `0x800–0x81F` (`0x812` retired) |
| [`Whisper`](Whisper.md) | Unique Entropy axe that gathers souls for Soul Cleave | `Zenderal - Whisper.esp` + 5 `.pex` + generated meshes/textures (not committed), in Patch Collection | `0x800–0x824` (807/808 retired) |
| [`OwlBow`](OwlBow.md) | Unique silver bow Snowveil; needs no arrows | `Zenderal - Owl Bow.esp` + 4 `.pex` + generated mesh/textures/energy arrows/snow art (not committed), in Patch Collection | `0x800–0x81E` |
| [`PerpetuumTheaterEVGATFix`](PerpetuumTheaterEVGATFix.md) | Floating plank and invisible walls at the Perpetuum Theater disabled | `Zenderal - Perpetuum Theater EVGAT Fix.esp` | none |
| [`EppiRivervilleCobbleRemoval`](EppiRivervilleCobbleRemoval.md) | EPPI Riverville's raised cobble plates and white road pieces removed | `Zenderal - EPPI Riverville Cobble Removal.esp` | none |
| [`LastWatchTrapdoorFix`](LastWatchTrapdoorFix.md) | Ark's Last Watch tower top can be climbed down again | `Zenderal - Last Watch Trapdoor Fix.esp` | none |
| [`NoLightningFlash`](NoLightningFlash.md) | Lightning flashes off; **disabled 2026-10-20** (True Storms removed) | `Zenderal - No Lightning Flash.esp` | none |
| [`DarkValleySunFix`](DarkValleySunFix.md) | Enderal's sunless weathers sunless again (sun-ray white-out) | `Zenderal - Dark Valley Sun Fix.esp` | none |
| [`AncientRuinsWaterFix`](AncientRuinsWaterFix.md) | Myths and Legends VI's Ancient Ruins: pond, sponges, mist fixed | `Zenderal - Ancient Ruins Water Fix.esp` | none (`0x800` retired) |
| [`MyradFlightPrice`](MyradFlightPrice.md) | Myrad flights cost 25 pennies, as the keeper says | `Zenderal - Myrad Flight Price.esp` | none |
| [`MeditationWaterFix`](MeditationWaterFix.md) | Meditation worldspace water no longer pops as sheets | `Zenderal - Meditation Water Fix.esp` | none |
| [`MaleTunicFix`](MaleTunicFix.md) | Men wear the men's tunic in Forgotten Homeland Part 1 | `Zenderal - Male Tunic Fix.esp` | none |
| [`CompanionHugFix`](CompanionHugFix.md) | Companions no longer play a kiss scene on activation | `Zenderal - Companion Hug Fix.esp` | none |
| [`JesparMerge`](JesparMerge.md) | Jespar's face, EGO record and Better Steel dagger merged | `Zenderal - Jespar Merge.esp` (own MO2 mod, `NoMatchInclude`) | none |
| [`MalphasFixesMerge`](MalphasFixesMerge.md) | Malphas' Blessing - Fixes merged onto the winners (Purge Calia's black face) | `Zenderal - Malphas Fixes Merge.esp` (own MO2 mod, `NoMatchInclude`) | none |
| [`EVGModestyOff`](EVGModestyOff.md) | EVG Conditional Idles' Modesty walks off | MO2 mod `Zenderal - EVG Modesty Off` (4 OAR `user.json`, generated, not committed) | none |
| [`EppiShortcutLeverFix`](EppiShortcutLeverFix.md) | EPPI shortcut portcullis lever can't be pulled from outside | `Zenderal - EPPI Shortcut Lever Fix.esp` | none |
| [`JesparLeanFix`](JesparLeanFix.md) | MQ07A: Jespar no longer leans inside a pine | `Zenderal - Jespar Lean Fix.esp` (in Patch Collection) | none |
| [`EVGATShipwreckFix`](EVGATShipwreckFix.md) | Stray climb prompts at the sunk Galleon Wreck disabled | `Zenderal - EVGAT Shipwreck Fix.esp` (in Patch Collection) | none |
| [`ElixirRatTailFix`](ElixirRatTailFix.md) | The Elixir asks for rat tail, not rat meat | `Zenderal - Elixir Rat Tail Fix.esp` (in Patch Collection) | none |
| [`Levelsystem21Cleanup`](Levelsystem21Cleanup.md) | References to 2.1's deleted Levelsystem quest dropped; Myrad price property filled | `Zenderal - 2.1 Levelsystem Cleanup.esp` | none |
| [`QyraIslandEditorIdFix`](QyraIslandEditorIdFix.md) | 2.1's Qyra Island worldspace EditorID restored for DynDOLOD | `Zenderal - Qyra Island EditorID Fix.esp` | none |
| [`UnresolvedRefsCleanup`](UnresolvedRefsCleanup.md) | 1192 references to undefined forms removed | `Zenderal - Unresolved References Cleanup.esp` | none |
| [`IronGolemClean`](IronGolemClean.md) | Mihail's Iron Golem without its colliding Skyrim cells | generated cleaned `mihailirongolem.esp` (not committed) | none |
| [`KittytailsPacksClean`](KittytailsPacksClean.md) | Kittytails' packs and Ghostlight without their colliding Skyrim records | generated cleaned `Aero.esl`, `KittySpellPack01.esl`, `Supernova.esl` (not committed) | none |
| [`RageEffectsRecolor`](RageEffectsRecolor.md) | Prophecy's Rage effects red/orange instead of pink | generated meshes + textures (not committed) | none |
| [`BiggieTraits171`](BiggieTraits171.md) | Biggie Traits at HEDR 1.71 so DynDOLOD reads it | generated same-name `Biggie Traits.esp` (not committed) | none |
| [`KataAffinities21`](KataAffinities21.md) | KataPUMB's 24 affinities ported to Enderal 2.1 | `Zenderal - KataPUMB Affinities 2.1.esp` + `_00E_AffinityControl.pex` | none |
| [`LostOneSalletFix`](LostOneSalletFix.md) | Plated Lost One's sallet + strap hidden | generated mesh (not committed) | none |
| [`LostOnesDismembering`](LostOnesDismembering.md) | Dismemberment for Lost Ones, skeletons, Enderal wolves, minotaurs | `Zenderal - Lost Ones Dismembering.esp` + DF JSON + generated limb meshes (not committed) | `0x800–0x832` (`0x833–0x83A` reserved) |
| [`ArpDismembering`](ArpDismembering.md) | Dismemberment for Arps with their own bodies | `Zenderal - Arp Dismembering.esp` + DF JSON + generated limb meshes (not committed) | `0x800–0x818` |
| [`BearDismembering`](BearDismembering.md) | Dismemberment for bears | `Zenderal - Bear Dismembering.esp` + DF JSON + generated limb/blood meshes (not committed) | `0x800–0x813` |
| [`FrostSpiderMotherFix`](FrostSpiderMotherFix.md) | Frostkrabblermutter `0E430A` visible again | `Zenderal - Frost Spider Mother Fix.esp` | none |
| [`VeiledWomanStatues`](VeiledWomanStatues.md) | Six Veiled Woman statues restored (lore) | `Zenderal - Veiled Woman Statues.esp` + MO2 mod `Zenderal - Veiled Woman Statue` (Enderal's mesh, not committed) | none |
| [`WhisperwoodFootsteps`](WhisperwoodFootsteps.md) | Footsteps on the Whisperwood soil | `Zenderal - Whisperwood Footsteps.esp` | none |
| [`MaceSpeed`](MaceSpeed.md) | 1H maces Speed 0.8 to 0.9 | `Zenderal - Mace Speed.esp` | none |
| [`StealthTuning`](StealthTuning.md) | Early sneaking made workable under EGO | `Zenderal - Stealth Tuning.esp` | none |
| [`ArmorBalance`](ArmorBalance.md) | Three mod armors put on EGO's crafting ladder | `Zenderal - Armor Balance.esp` | none |
| [`GrassBounds`](GrassBounds.md) | Object bounds for bound-less grass (NGIO/TexGen); grass LOD setup | `Zenderal - Grass Bounds.esp` | none |
| [`TreeLOD21Match`](TreeLOD21Match.md) | 3D tree LOD models matched to and built for Enderal 2.1 | 5 re-matched + 85 built 3D tree LOD models (two MO2 mods, not committed) | none |
| [`OldCemeteryCryptFix`](OldCemeteryCryptFix.md) | Old Cemetery crypt house visible; prologue ship deck decals disabled | `Zenderal - Old Cemetery Crypt Fix.esp` | none |
| [`Goblins`](Goblins.md) | Goblins as their own creature: 492 placed, with dismemberment | `Zenderal - Goblins.esp` + respawn `.pex` + generated meshes (not committed); `Zenderal - Goblins Dismembering.esp` + DF JSON + generated limb/cap meshes | `0x800–0xB29`; Dismembering `0x800–0x836` |
| [`EnemyDensity`](EnemyDensity.md) | 922 extra enemies in 187 groups across Vyn | `Zenderal - Enemy Density.esp` | `0x800–0xD9B` |
| [`MusketHandling`](MusketHandling.md) | Musket dodge lock, aim slowdown, reload on demand, guns pointed at the crosshair; enemy pistol reloads | `ZenMusketHandling.dll` | none |
| [`TriumvirateSEMeshes`](TriumvirateSEMeshes.md) | **Retired 2026-10-28**, not the cause | converted mesh (not committed) | none |
| [`ZarAhTextureFix`](ZarAhTextureFix.md) | Zar'Ah's hair and scars back | copied textures (not committed) | none |
| [`ArkGateSiegeFix`](ArkGateSiegeFix.md) | **Enderal 2.0 only, never ship with 2.1**: Black Light siege gate opens | `Zenderal - Ark Gate Siege Fix.esp` + 2 scripts | `0x800–0x801` |
| [`RemoveSmallRocksFix`](RemoveSmallRocksFix.md) | Black ground rocks after Bottled Shaders 2.0 hidden | 3 generated meshes, MO2 mod `Zenderal - Remove Small Rocks Fix` (not committed) | none |
| [`GroundCoverAlphaFix`](GroundCoverAlphaFix.md) | Tropical ground cover no longer draws as green squares | generated meshes (not committed) | none |
| [`PusBeetleFixes`](PusBeetleFixes.md) | Pus beetle ranged hits register; spit has no knockback | `Zenderal - Pus Beetle Fixes.esp` + generated `skeleton.nif` (not committed) | none |
| [`AimFacingLock`](AimFacingLock.md) | Body faces the camera while aiming; **not in the list any more** | `ZenAimFacingLock.dll` | none |
| [`FemaleCrossbowAimWalk`](FemaleCrossbowAimWalk.md) | Female characters no longer turn a musket/crossbow left on W+A | OAR submod + 6 vanilla clips (not committed) | none |
| [`PerkOverhaul`](PerkOverhaul.md) | Class perk rework on top of EGO (Blade Master, Vagrant, Infiltrator, Trickster) | `Zenderal - Perk Overhaul.esp` + `.pex` | `0x800–0x8FF` |
| [`TraitsRework`](TraitsRework.md) | 18 Enderal-specific traits in the trait menu | `Zenderal - Traits.esp` | `0x800–0x88F` |
| [`StancesNoIcon`](StancesNoIcon.md) | No stance icon over the player's head | `Zenderal - Stances No Icon.esp` | none |
| [`StancesSwitchBlockFix`](StancesSwitchBlockFix.md) | Stance keys no longer leave dual wielders stuck blocking | recompiled `stances_script` | none |
| [`ReadTheRoomEnderal`](ReadTheRoomEnderal.md) | Helmets come off in Enderal's towns | `Zenderal - Read the Room Enderal.esp` | none |
| [`BloodyCritSound`](BloodyCritSound.md) | Own bloody crit sound | `Zenderal - Bloody Crit Sound.esp` + 1 loose `.wav` (not committed) | none |
| [`LevelUpSound`](LevelUpSound.md) | Own level-up sound | `Zenderal - Level Up Sound.esp` + 1 loose `.wav` (not committed) | none |
| [`ZenKeyTrace`](ZenKeyTrace.md) | Stance hotkeys on 1.7.104 | `ZenKeyTrace.dll` | none |
| [`CreatureRagdollFix`](CreatureRagdollFix.md) | Death/ragdoll contact edit and draugr get-up pose fix (Pandora) | Pandora patch `zragfix` | none |
| [`ZenPlayer3DTrace`](ZenPlayer3DTrace.md) | **Testing tool**: player race, skin and 3D tree | `ZenPlayer3DTrace.dll` | none |
| [`ZenExceptionTrace`](ZenExceptionTrace.md) | **Testing tool**: first-chance exceptions of a chosen plugin | `_ZenExceptionTrace.dll` | none |
| [`ZenRagdollTrace`](ZenRagdollTrace.md) | **Testing tool**: ragdoll and get-up state | `ZenRagdollTrace.dll` | none |
| [`ZenWaterTrace`](ZenWaterTrace.md) | **Testing tool**: Unified Water LOD tiles | `ZenWaterTrace.dll` | none |
| [`ZenSkySyncTrace`](ZenSkySyncTrace.md) | **Testing tool**: sun and light around lightning | `ZenSkySyncTrace.dll` | none |
| [`ZenTextureTrace`](ZenTextureTrace.md) | **Testing tool**: textures not loaded on the GPU | `ZenTextureTrace.dll` | none |
| [`SkySyncLightningFix`](SkySyncLightningFix.md) | Lightning no longer sweeps the daylight under Sky Sync | `ZenSkySyncLightning.dll` | none |
| [`AirborneGetUpFix`](AirborneGetUpFix.md) | Ragdolls hit in flight no longer freeze mid-air; hits on them land | `ZenAirborneGetUpFix.dll` | none |
| [`DFSlowTimeGuard`](DFSlowTimeGuard.md) | Dismembering Framework can't cancel Seismic Stomp's slow time | `ZenDFSlowTimeGuard.dll` | none |
| [`SkeletonRagdollFix`](SkeletonRagdollFix.md) | Skeleton ragdolls bend instead of an A-pose | generated loose `skeletons.hkx` (not committed) | none |
| [`BearRagdollFix`](BearRagdollFix.md) | Bear ragdolls no longer twist | generated loose bear `skeleton.hkx` (not committed) | none |
| [`TestingCheats`](TestingCheats.md) | **Testing tool**: level-ups, EP, Prophecy points | `Zenderal - Testing Cheats.esp` + 2 scripts | `0x800–0x804` |
| [`CallCompanions`](CallCompanions.md) | Lesser power that brings companions and summons to the player | `Zenderal - Call Companions.esp` + 2 scripts | `0x800–0x803` |
| [`LostOneArcherAmmo`](LostOneArcherAmmo.md) | Undead archers keep shooting; undead melee fighters attack | `Zenderal - Lost One Archer Ammo.esp` | none |
| [`ThirdPersonSpellAim`](ThirdPersonSpellAim.md) | Third-person spells hit the crosshair (Hit Where You Aim + SmoothCam settings) | third-party Hit Where You Aim + `Zenderal - Settings`' `SmoothCam.json` | none |
| [`HWYAMusketFix`](HWYAMusketFix.md) | Hit Where You Aim no longer points muskets straight up | `Zenderal - HWYA Musket Fix.esp` | none |
| [`SpellAimTrace`](SpellAimTrace.md) | **Testing tool**: player projectile launch and impact | `ZenSpellAimTrace.dll` | none |
| [`CastingBarAE`](CastingBarAE.md) | Casting Bar rebuilt for 1.7.104 | `CastingBar.dll` | none |
| [`PerformanceProfile`](PerformanceProfile.md) | Four pick-one INI options (Performance, Standard, Ultra, 4K) and the Performance MO2 profile for 8 GB cards at 1080p (beta, ships after 1.0.1) | generated: `Zenderal - INI *` mods + profile (not committed) | none |
| [`AspectLayout`](AspectLayout.md) | Resolution, HUD aspect layout, main menu and DPI set automatically | `_ZenAspectLayout.dll` + ini + generated layout sets (not committed) | none |
| [`SilvergroveStoneWalls`](SilvergroveStoneWalls.md) | Desert-town stone walls retextured | generated meshes + textures (not committed) | none |
| [`PBRLandscapeMeshMatch`](PBRLandscapeMeshMatch.md) | Rock meshes wear the land's PBR ground (no pale sand patches) | 8 generated PGPatcher JSONs (not committed) | none |
| [`SPRPBRTweaks`](SPRPBRTweaks.md) | Duenenhaim PBR parallax reduced | 8 generated PGPatcher JSONs (not committed) | none |
| [`TerrainParallaxShadowDistance`](TerrainParallaxShadowDistance.md) | Terrain parallax shadow distance doubled; small ground pebbles fade in instead of popping | 6 generated Bottled Shaders files (not committed) | none |
| [`HighPolyDefaultHeads`](HighPolyDefaultHeads.md) | **Retired 2026-10-25** (froze the game) for HighPolyPlayerHead | `Zenderal - High Poly Default Heads.esp` | none |
| [`HighPolyPlayerHead`](HighPolyPlayerHead.md) | High Poly Head as the player's default head, player only; the curator's ten presets as the race menu's male and female defaults | `ZenHighPolyPlayerHead.dll`, ten `.jslot` | none |
| [`UnskippableCinematics`](UnskippableCinematics.md) | Cinematics can't be skipped by a stray key press | 7 recompiled SureAI scripts | none |
| [`PrettyRighteousPathSMP`](PrettyRighteousPathSMP.md) | Righteous Path cuirass flaps with cloth physics | 8 generated meshes (not committed) + `ZenRighteousPathFlaps.xml` | none |
| [`KnightOfThePath`](KnightOfThePath.md) | ERA's Righteous Path remaster as its own five-piece set | `Zenderal - Knight of the Path.esp` + 25 meshes copied from ERA (not committed) | `0x800–0x813` |
| [`NoCombatMusic`](NoCombatMusic.md) | Battles keep the area's music (opt-in mod) | `Zenderal - No Combat Music.esp` | none |
| [`UnifiedWaterEnderal`](UnifiedWaterEnderal.md) | Vyn's distant sea complete under Unified Water | generated `Zenderal - Vyn Full Extend.esp` (not committed) | `0x800–0x8562` |
| [`UnifiedWaterGridFix`](UnifiedWaterGridFix.md) | Unified Water's tiles aligned to Vyn's LOD grid | `ZenUnifiedWaterGrid.dll` | none |
| [`SteaminTWoEWeatherList`](SteaminTWoEWeatherList.md) | Steamin ENB mapped to the list's unmapped weathers | generated `Root/enbseries/_weatherlist.ini` (not committed) | none |
| [`IEDPistolHolsters`](IEDPistolHolsters.md) | Pistols and staves holstered apart | IED ExtraGearNodes file + generated IED export (not committed) | none |
| [`MarksmanRename`](MarksmanRename.md) | "Archery" reads Marksman everywhere | `Zenderal - Marksman Rename.esp` | none |
| [`RemoteCastAimFix`](RemoteCastAimFix.md) | Channeled spells follow TDM's target lock; Smite and other RemoteCasts strike their target again | `ZenRemoteCastAim.dll` | none |
| [`HWYAEmptyAmmoFix`](HWYAEmptyAmmoFix.md) | Firing the last arrow or bullet no longer crashes | `ZenHWYAEmptyAmmo.dll` | none |
| [`WheelerSaveFix`](WheelerSaveFix.md) | Wheeler's wheels survive accented item names | `ZenWheelerSaveFix.dll` | none |
| [`CBBENeverNudeMorphs`](CBBENeverNudeMorphs.md) | NeverNude underwear follows body sliders | generated `femalebody.tri` (not committed) | none |
| [`EmbersXDForges`](EmbersXDForges.md) | Forges get Embers XD's coals | 2 meshes copied from Embers XD (not committed) | none |
| [`EnderalWaterfallMeshes`](EnderalWaterfallMeshes.md) | Enderal's own thin-waterfall meshes over Particle Patch's (not in effect since 2026-12-11) | 6 of Enderal's own meshes in Patch Collection (not committed) | none |
| [`WaterfallMistEdgeFix`](WaterfallMistEdgeFix.md) | Waterfall mist no longer draws as hard-edged rectangles under Water for ENB | 15 generated meshes, MO2 mod `Zenderal - Waterfall Mist Edge Fix` (not committed) | none |
| [`CrystalTreeRigFix`](CrystalTreeRigFix.md) | Arcane Tree trunk no longer tears into slabs (Enderal 2.1's rig) | Enderal 2.1's own `crystaltree03.nif`, MO2 mod `Zenderal - Crystal Tree Rig Fix` (not committed) | none |
| [`GrassReedsFix`](GrassReedsFix.md) | Enderal's grass reeds no longer draw as flat grey silhouettes | 1 generated mesh, MO2 mod `Zenderal - Grass Reeds Fix` (not committed) | none |
| [`FatLeoranSignFix`](FatLeoranSignFix.md) | The Fat Leoran's sign shows Enderal's artwork, not Skyrim's Bee and Barb | `Zenderal - Fat Leoran Sign Fix.esp` + mesh + texture (not committed), in Patch Collection | `0x800` |
| [`TextureSwapFixes`](TextureSwapFixes.md) | Ore veins, campfires, stream ends, blue carpets: Enderal's texture swaps back on the right part | `Zenderal - Texture Swap Fixes.esp`, in Patch Collection; needs a PG Patcher run | none |
| [`TippedWaterfallFix`](TippedWaterfallFix.md) | MQ01 mill-dam stream no longer sprays sideways | `Zenderal - Tipped Waterfall Fix.esp` + Enderal's mesh (not committed) | `0x800` |
| [`FoggyNightsChance`](FoggyNightsChance.md) | Foggy nights about 30% of the time | recompiled `FogNightScript.pex` | none |
| [`ControllerLayout`](ControllerLayout.md) | The whole pad layout as one mod | `Zenderal - Controller Layout.esp` + `.pex` + every input config file | `0x800` |
| [`CollisionMoppFix`](CollisionMoppFix.md) | Broken collision data in 165 meshes (SkyParkour, aim-ray, camera, contact-material crashes) | 165 generated meshes (not committed) | none |
| [`ConvexPlanesFix`](ConvexPlanesFix.md) | Zero-normal convex hulls rebuilt (Ark bank vault crash) | 29 generated meshes (not committed) | none |
| [`CrystalDynamicReflections`](CrystalDynamicReflections.md) | Crystals and mounds re-lit for Bottled Shaders | 81 generated meshes + a static cubemap + a flat normal + Light Placer JSON, MO2 mod `Zenderal - Crystal Reflections` (not committed) | none |
| [`OxygenMeterLoadFix`](OxygenMeterLoadFix.md) | Oxygen Meter 2 loading-screen crash | patched `oxygenMeter2.dll` (not committed) | none |
| [`CoreImpactRemovedTargetFix`](CoreImpactRemovedTargetFix.md) | Core Impact Framework crash on a removed target | patched `CoreImpactFramework.dll` (not committed) | none |
| [`ChocolatePoiseFortifyFix`](ChocolatePoiseFortifyFix.md) | A Fortify Health ending (Blessing of Life recast) no longer staggers the player | patched `ChocolatePoiseReforged.dll` (not committed) | none |
| [`FHRFirstPerson`](FHRFirstPerson.md) | For Honor Reforged's directional attacks and parry in first person | generated OAR mod `Zenderal - FHR First Person` (1,503 clips, not committed) | none |
| [`LSdFHighStance`](LSdFHighStance.md) | **Shelved 2026-11-10**: Le Sentiment du Fer as the High stance | generated OAR mod `Zenderal - Le Sentiment du Fer High Stance` (960 clips, not committed) | none |
| [`StanceMovesets`](StanceMovesets.md) | Third-person movesets per stance (F1/F2/F3) | MO2 mod `Zenderal - Stance Overlays` (68 OAR `user.json`, nothing else) over 11 untouched Nexus mods | none |
| [`FirstPersonFistCombo`](FirstPersonFistCombo.md) | First-person fists combo on left click | Pandora patch `zfistcombo` | none |
| [`SmoothMovesetSpellIdle`](SmoothMovesetSpellIdle.md) | One-handed weapon + left-hand spell no longer replays the start idle every 1.3 s | 17 OAR `config.json` in Patch Collection (generated) | none |
| [`FirstPersonDrawFix`](FirstPersonDrawFix.md) | First-person dagger/axe/mace draws no longer loop and lock attacks | Pandora patch `zfpd` | none |
| [`PowerAttackPitch`](PowerAttackPitch.md) | Locked-on power attacks pitch down at short enemies | Pandora patch `zpapitch` | none |
| [`FirstPersonUnarmedStances`](FirstPersonUnarmedStances.md) | First-person fist set per stance | OAR `user.json` overlays + `Zenderal - JellyFish Unarmed Sounds.esp` + BDI json | `0x800` (sounds plugin) |
| [`FHRFistSCAROff`](FHRFistSCAROff.md) | Unarmed NPCs attack again | OAR `user.json` in Patch Collection (generated) | none |
| [`FHRDirectionalStripFix`](FHRDirectionalStripFix.md) | Side attacks strip For Honor Reforged's empowered-attack arrows | `Zenderal - FHR Directional Strip Fix.esp` | none |
| [`FHRDirectionalFrequency`](FHRDirectionalFrequency.md) | Enemies use directional attacks and arrows more often | `Zenderal - FHR Directional Frequency.esp` + 169 generated OAR `user.json` (not committed) | `0x800` |
| [`FogWood`](FogWood.md) | Endless-wave arena with themed hordes and seven Lightborn bosses | `Zenderal - Fog Wood.esp` | `0x800–0x337A` |
| [`FogWoodDev`](FogWoodDev.md) | **The curator's own, never shipped**: Fog Wood dev mode; god mode in Zen's fight too | `Zenderal - Fog Wood Dev.esp` (MO2 mod `Zenderal - Fog Wood Dev (testing)`, Wabbajack Ignore) | `0x800` |
| [`WolfMountTurning`](WolfMountTurning.md) | Father Shadow (wolf mount) turns | `Zenderal - Wolf Mount Turning.esp` | none |
| [`ZenMountTrace`](ZenMountTrace.md) | **Testing tool**: ridden mount heading | `ZenMountTrace.dll` | none |
| [`ZenNightEyeTrace`](ZenNightEyeTrace.md) | Testing tool, not part of the list: logs Bottled Shaders' Night Eye state | `ZenNightEyeTrace.dll` | none |
| [`ZenParryTrace`](ZenParryTrace.md) | **Testing tool**: For Honor Reforged's parry chain | `ZenParryTrace.dll` | none |
| [`PistolRamrodReload`](PistolRamrodReload.md) | Ramrod reload after a pistol shot, player and enemies | `Zenderal - Pistol Ramrod Reload.esp` + `.pex` + OAR clips + Pandora patch `zpistolreload` + SPID ini | `0x800–0x810` |
| [`ZenBoneTrace`](ZenBoneTrace.md) | **Testing tool**: arm bones after a shot | `ZenBoneTrace.dll` | none |
| [`ZenPistolNPCTrace`](ZenPistolNPCTrace.md) | **Testing tool**: NPC pistol graph and casting state | `ZenPistolNPCTrace.dll` | none |
| [`CompassNavigationOverhaulFork`](CompassNavigationOverhaulFork.md) | Compass Navigation Overhaul rebuilt for 1.7.104, null-safe | rebuilt `CompassNavigationOverhaul.dll` | none |
| [`FittingRoom`](FittingRoom.md) | Fitting Room rebuilt for 1.7.104; Seamstone sold by two vendors | `Zenderal - Fitting Room_DISTR.ini` + rebuilt `FittingRoom.dll` (1.2.0-zen1) | none |
| [`SkyrimVanitySystem`](SkyrimVanitySystem.md) | Skyrim Vanity rebuilt for 1.7.104; hides unwearable armor | rebuilt `SkyrimVanitySystem.dll` + its `en.json`, written into the MO2 mod `Skyrim Vanity System` | none |
| [`EsmeDressStatic`](EsmeDressStatic.md) | Esme's dress no longer explodes | generated meshes, MO2 mod `Zenderal - Esme Dress Static` (not committed) | none |
| [`MalphasBlessingUnderwear`](MalphasBlessingUnderwear.md) | Malphas' Blessing women wear underwear (SFW) | generated meshes, MO2 mod `Zenderal - Malphas' Blessing Underwear` (not committed) | none |
| [`RhalataMaskChinFix`](RhalataMaskChinFix.md) | Chins no longer clip through the Rhalata Voice mask | generated meshes, MO2 mod `Zenderal - Rhalata Mask Chin Fix` (not committed) | none |
| [`VeldunFuturaFont`](VeldunFuturaFont.md) | Vel'dun UI in Futura | MO2 mod `Zenderal - Vel'dun Futura Font` (`Interface/fontconfig.txt`) | none |
| [`ResponsiveGroundsEnderal`](ResponsiveGroundsEnderal.md) | Footstep particles know Enderal's ground textures | MO2 mod `Zenderal - Responsive Grounds Enderal` (`SKSE/Plugins/ResponsiveGrounds.json`) | none |
| [`EnderalTogether`](EnderalTogether.md) | **Testing, opt-in**: co-op (Skyrim Together Reborn for Enderal) | MO2 mod `Zenderal - Enderal Together (testing)` + profile `Ultra - Co-op (testing)` | none |
| [`ArcaneFeverGauge`](ArcaneFeverGauge.md) | Arcane Fever gauge beside the health bars | `Zenderal - Arcane Fever Gauge.esp` + 2 `.pex` + SkyUI widget `arcanefever.swf` + MCM Helper page | `0x800–0x801` |
| [`AnimatedPotionBottles`](AnimatedPotionBottles.md) | The bottle in hand is the potion's own | generated `meshes/Animobjects` props, MO2 mod `Zenderal - Animated Potion Bottles` (not committed) | none |
| [`EnemyThreat`](EnemyThreat.md) | Enemies scale with Prophecy points; bosses tougher, enrage once | `Zenderal - Enemy Threat.esp` + 2 scripts + SPID ini | `0x800–0x80E` |
| [`BloodSpurtFreezeFix`](BloodSpurtFreezeFix.md) | Zero-length blood spurts that froze the game removed | recompiled `zbloodnpc` (Enhanced Blood Textures, DF patch copy) | none |
| [`UndercityWaterFix`](UndercityWaterFix.md) | Undercity murky water no longer draws as grey sheets | `Zenderal - Undercity Water Fix.esp` | none |
| [`AltStartTomeFix`](AltStartTomeFix.md) | Alt Start chest gives EGO's Psionic Push tome | `Zenderal - Alt Start Tome Fix.esp` | none |
| [`LegendaryEnemiesTomeFix`](LegendaryEnemiesTomeFix.md) | Legendary enemies no longer drop retired or merchant-exclusive tomes | `Zenderal - Legendary Enemies Tome Fix.esp` | none |
| [`NightEyeShaderFix`](NightEyeShaderFix.md) | Night Eye brightens under Bottled Shaders | `Zenderal - Night Eye Shader Fix.esp` | none |
| [`FramebufferTextureFix`](FramebufferTextureFix.md) | Repairs the game's null framebuffer texture so Bottled Shaders' Night Eye and Camera FX draw | `ZenFramebufferTextureFix.dll` (in Patch Collection) | none |
| [`PrettyFineBootsFix`](PrettyFineBootsFix.md) | Men's Fine Clothes 02 boots cover the shins | `Zenderal - Pretty Fine Boots Fix.esp` | none |
| [`ScarlettNightHoodFix`](ScarlettNightHoodFix.md) | The Eye of the Scarlett Night is Enderal's set hood again | `Zenderal - Scarlett Night Hood Fix.esp` | none |
| [`QuickLootQuestContainers`](QuickLootQuestContainers.md) | QuickLoot leaves two quest containers alone | `QuickLootIE.json` in Zenderal - Settings (generated) | none |
| [`LockOnRangedDamage`](LockOnRangedDamage.md) | Ranged weapons do 60% damage while locked on | `Zenderal - Lock-On Ranged Damage.esp` | `0x800` |
| [`NpcBubbleWards`](NpcBubbleWards.md) | NPCs cast the Spell Ward Rework's bubble | `Zenderal - NPC Bubble Wards.esp` | none |
| [`ProphecySets`](ProphecySets.md) | One armor set per Prophecy tree, dropped by unique bosses | `Zenderal - Prophecy Armor Sets.esp` + `ZPS_BannerRallyEffect.pex` + `ZPS_EclipseWardEffect.pex` + Starling Tinker textures/trim meshes + Deathbinder belt textures (generated, not committed) | `0x800–0xC3C` |
| [`PathlessHand`](PathlessHand.md) | Thieves' guild in Ark's Undercity: intro, radiant jobs, fight club | `Zenderal - Pathless Hand.esp` + 11 `.pex` | `0x800–0xF7F`, sparse |
| [`Necromancers`](Necromancers.md) | The Unsent: 31 ritual camps, a quest, the Hall of the First and the boss Zen | `Zenderal - Necromancers.esp` + 8 `.pex` + TrueHUD ini (+ generated belt textures, pentagram meshes, the night mote, Zen's facegen + voice, not committed) | `0x800–0xFFD`, sparse; the hall plugin has its own |
| [`NoCrystalBases`](NoCrystalBases.md) | The flat, pale ground pieces under Enderal's crystal clusters (look test, curator's taste) | `Zenderal - No Crystal Bases.esp` | none (4 overrides) |

Not a patch: [`FogWoodLightbornLines.md`](FogWoodLightbornLines.md), the voice lines to record for the Fog Wood.
