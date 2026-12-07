# Patches

One doc per folder in `src/`: what it ships, its FormID block, how it works and what it cost to learn. `CLAUDE.md` keeps a one-line row per patch; the detail lives here.

| Patch | Ships | Block |
|---|---|---|
| [`RelentlessSwordPatreon`](RelentlessSwordPatreon.md) | `Zenderal - Relentless Sword.esp` | `0x800–0x831` |
| [`MagicPatches`](MagicPatches.md) | `Zenderal - Magic Patches.esp` | _(none used)_ |
| [`KataFixes`](KataFixes.md) | `Zenderal - Kata Fixes.esp` | _(none used)_ |
| [`SkipPrologue`](SkipPrologue.md) | `Zenderal - Skip The Prologue.esp` | `0x800–0x802` |
| [`FasterSprint`](FasterSprint.md) | `Zenderal - Faster Sprint.esp` | none (overrides only) |
| [`QuieterWaterfalls`](QuieterWaterfalls.md) | `Zenderal - Quieter Waterfalls.esp` | none (overrides only) |
| [`QuieterFires`](QuieterFires.md) | `Zenderal - Quieter Fires.esp` | none (overrides only) |
| [`DynamicDodgeNoSway`](DynamicDodgeNoSway.md) | **no plugin** (OAR files only) | none |
| [`DynamicDodgeShotFix`](DynamicDodgeShotFix.md) | `Zenderal - Dynamic Dodge Shot Fix.esp` | none (overrides only) |
| [`HalfStarlingDS`](HalfStarlingDS.md) | `Zenderal - Half Starling DS Races.esp` | none (overrides only) |
| [`RiverBush`](RiverBush.md) | `Zenderal - RiverBush.esp` | `0x800–0x81F` |
| [`SettingsApplier`](SettingsApplier.md) | `Zenderal - Settings Applier.esp` + `ZEN_SettingsApplier.pex` | `0x800` |
| [`FHRParryPoise`](FHRParryPoise.md) | `Zenderal - FHR Parry Poise.esp` | none (overrides only) |
| [`ChocolatePoiseEnderal`](ChocolatePoiseEnderal.md) | `Zenderal - Chocolate Poise Enderal Fix.esp` + `ZenCPRFactionFix.dll` (NSF) | `0x800–0x808` |
| [`BrawlFixes`](BrawlFixes.md) | *(no plugin — two recompiled scripts)* | _(none)_ |
| [`NpcPotions`](NpcPotions.md) | `Zenderal - NPC Potions_DISTR.ini` | _(none — SPID config, no plugin)_ |
| [`FittingRoom`](FittingRoom.md) | `Zenderal - Fitting Room_DISTR.ini` + rebuilt `FittingRoom.dll` (1.2.0-zen1, GPL) | _(none — SPID config + a DLL, no plugin)_ |
| [`SkyrimVanitySystem`](SkyrimVanitySystem.md) | rebuilt `SkyrimVanitySystem.dll` (1.4.10, GPL) + its `en.json`, with *Hide unwearable* | _(none — a DLL, no plugin)_ |
| [`ControllerTweaks`](ControllerTweaks.md) | **RETIRED 2026-10-20**, was *(no plugin — three file overrides)* | _(none)_ |
| [`OldTempleWeather`](OldTempleWeather.md) | `Zenderal - Old Temple Weather.esp` | none (overrides only) |
| [`BakaHeroMenu`](BakaHeroMenu.md) | **RETIRED 2026-10-14**, was *(no plugin — `SKSE/Plugins/BakaHeroMenu.dll`)* | _(none)_ |
| [`TrueHUDCombatIcons`](TrueHUDCombatIcons.md) | *(no plugin — `SKSE/Plugins/ZenTrueHUDCombatIcons.dll` + configs)* | _(none)_ |
| [`FrostAtronachSEFix`](FrostAtronachSEFix.md) | *(no plugin — converted meshes, MO2 mod `Zenderal - Frost Atronach SE Fix`)* | _(none)_ |
| [`PrecisionLiftFix`](PrecisionLiftFix.md) | **RETIRED 2026-10-13**, was *(no plugin — converted `actors/atronachfrost/character assets/skeleton.nif` + diagnostic `SKSE/Plugins/ZenPrecisionLiftFix.dll`, MO2 mod `Zenderal - Precision Lift Fix`)* | _(none)_ |
| [`PrecisionFork`](PrecisionFork.md) | Reinstated 2026-10-16 *(rebuilt `Precision.dll` + `Precision_ZenderalFixes.ini`, MO2 mod `Zenderal - Precision Fork`, sorted directly ABOVE `Precision`)* | _(none)_ |
| [`ZenTraitsFixes`](ZenTraitsFixes.md) | *(no plugin — one recompiled script)* | _(none)_ |
| [`LearningBooks`](LearningBooks.md) | **RETIRED 2026-10-14**, was `Zenderal - Learning Books Grant Learning Points.esp` | `0x800–0x802` |
| [`MCODirectionalPowerAttacks`](MCODirectionalPowerAttacks.md) | `Zenderal - MCO Directional Power Attacks.esp` | none (overrides only) |
| [`PrettyArmoryEGO`](PrettyArmoryEGO.md) | `Zenderal - Pretty Armory EGO Patch.esp` | none (overrides only) |
| [`ArkMyradPlatformFix`](ArkMyradPlatformFix.md) | `Zenderal - Ark Myrad Platform Fix.esp` | none (overrides only) |
| [`ArkMarketTreeFix`](ArkMarketTreeFix.md) | `Zenderal - Ark Market Tree Fix.esp` | none (overrides only) |
| [`ArkBridgeOverhaulFixes`](ArkBridgeOverhaulFixes.md) | `Zenderal - Ark Bridge Overhaul Fixes.esp` | `0x800–0x817` |
| [`EppiRivervilleStatues`](EppiRivervilleStatues.md) | `Zenderal - EPPI Riverville Statues Patch.esp` | none (overrides only) |
| [`FeverDeathLatchFix`](FeverDeathLatchFix.md) | *(no plugin — one recompiled script)* | _(none)_ |
| [`UndeadCreaturesReplacerEGO`](UndeadCreaturesReplacerEGO.md) | `Zenderal - Undead Creatures Replacer EGO Patch.esp` | none (overrides only) |
| [`EnderalTextureRestores`](EnderalTextureRestores.md) | *(no plugin — loose textures, MO2 mod `Zenderal - Enderal Texture Restores`)* | _(none)_ |
| [`PrettyFemaleMeshRestores`](PrettyFemaleMeshRestores.md) | *(no plugin — loose meshes, MO2 mod `Zenderal - Pretty Female Mesh Restores`)* | _(none)_ |
| [`TerrainTextureSetFix`](TerrainTextureSetFix.md) | `Zenderal - Terrain Texture Set Fix.esp` | none (overrides only) |
| [`MissingParallaxHeights`](MissingParallaxHeights.md) | *(no plugin — loose textures, MO2 mod `Zenderal - Missing Parallax Heights`)* | _(none)_ |
| [`ArkWallCurbFix`](ArkWallCurbFix.md) | *(no plugin — Enderal's original meshes, MO2 mod `Zenderal - Ark Wall Curb Fix`)* | _(none)_ |
| [`ApocalypseNaviFix`](ApocalypseNaviFix.md) | *(HOTFIX — rebuilt `Apocalypse - Magic of Skyrim.esp`, MO2 mod `Zenderal - Apocalypse NAVI Fix`)* | _(none)_ |
| [`TriumvirateTomeFix`](TriumvirateTomeFix.md) | *(HOTFIX — rebuilt `Triumvirate - Mage Archetypes.esp`, MO2 mod `Zenderal - Triumvirate Tome Fix`)*: 45 Adept+ tome lists no longer at 100% chance of nothing | _(none)_ |
| [`Prophecy`](Prophecy.md) | `Zenderal - Prophecy.esp` + 2 scripts + `NetScriptFramework/Plugins/CustomSkill.Prophecy.config.txt` | `0x800–0x807` |
| [`ImprovedCameraSheatheFix`](ImprovedCameraSheatheFix.md) | *(no plugin — `SKSE/Plugins/ZenICSheatheFix.dll`)* | _(none)_ |
| [`HorseCloakFluffFix`](HorseCloakFluffFix.md) | `Zenderal - Horse Cloak Fluff Fix.esp` + 2 generated meshes | none (overrides only) |
| [`DintHairs`](DintHairs.md) | *(rebuilt third-party plugins, MO2 mods `[Dint999] BDOR Hairs - Hairs Only` / `[Dint999] HairPack02 - Hairs Only`)* | _(none)_ |
| [`GuardFalconer`](GuardFalconer.md) | `Zenderal - Guard Falconer Patch.esp` | none (overrides only) |
| [`MoonsteelPretty`](MoonsteelPretty.md) | `Zenderal - Moonsteel Pretty Patch.esp` + 2 loose meshes | none (overrides only) |
| [`FlintlockOverhaul`](FlintlockOverhaul.md) | `Zenderal - Flintlock Overhaul.esp` + `ZP_FlintlockAmmoPlayerScript.pex` + `Zenderal - DAR Rifles Recipes Off.esp` + `_KID.ini` + Wheeler icons | `0x800–0x815` |
| [`DragonPriestStaffSwap`](DragonPriestStaffSwap.md) | *(no plugin — loose meshes, MO2 mod `Zenderal - Dragon Priest Staff Swap`)* | _(none)_ |
| [`StaffDrawFix`](StaffDrawFix.md) | *(no plugin — OAR submod, MO2 mod `Zenderal - Staff Draw Fix`)* | _(none)_ |
| [`LoopPistolAnims`](LoopPistolAnims.md) | *(no plugin — OAR mod, MO2 mod `Zenderal - Loop Pistol Animations`)* | _(none)_ |
| [`NoScreenFlashes`](NoScreenFlashes.md) | `Zenderal - No Screen Flashes.esp` | none (overrides only) |
| [`EnderalPairedAnims`](EnderalPairedAnims.md) | *(no plugin — Pandora-native patch `Pandora_Engine/mod/zpaired`, MO2 mod `Zenderal - Enderal Paired Animations`)* | _(none)_ |
| [`DBVOPlayerLipSync`](DBVOPlayerLipSync.md) | *(no plugin — `ZenDBVOLipSync.dll` + CCC `SD_user.ini`, MO2 mod `Zenderal - DBVO Player Lip Sync`)* | _(none)_ |
| [`CCCStandDown`](CCCStandDown.md) | *(no plugin — `ZenCCCStandDown.dll` + `.ini`, MO2 mod `Zenderal - CCC Stand Down`)* | _(none)_ |
| [`GamepadCombos`](GamepadCombos.md) | *(no plugin — `ZenGamepadCombos.dll` + `.ini`, MO2 mod `Zenderal - Gamepad Combos`)* | _(none)_ |
| [`Fuse00ArmorRaces`](Fuse00ArmorRaces.md) | `Zenderal - Fuse00 Armor Races.esp` | none (overrides only) |
| [`EGO21Compat`](EGO21Compat.md) | `Zenderal - EGO 2.1 Compatibility.esp` | none (overrides only) |
| [`GrassLightingFix`](GrassLightingFix.md) | *(generated meshes, `Zenderal - Grass Lighting Fix`)* | none |
| [`TextureRename21Fix`](TextureRename21Fix.md) | *(generated textures, `Zenderal - 2.1 Texture Rename Fix`)* | none |
| [`SuraClaymoreFix`](SuraClaymoreFix.md) | `Zenderal - Sura Claymore Fix.esp` | none (overrides only) |
| [`RaySensePriority`](RaySensePriority.md) | **no plugin** (OAR files only) | none |
| [`ReversalShadow`](ReversalShadow.md) | `Zenderal - Reversal Shadow.esp` + generated meshes/texture/sound | `0x800–0x808` |
| [`ClockworkThunder`](ClockworkThunder.md) | `Zenderal - Clockwork Thunder.esp` + 2 `.pex` + generated mesh/textures + shot and reload `.wav`s + reload clip copies (in Patch Collection) | `0x800–0x80E` |
| [`StingAndRise`](StingAndRise.md) | `Zenderal - Sting and Rise.esp` + 5 `.pex` + Sting and Rise meshes (spider; sun pommel + wings) + 2 enchant-art meshes + 2 burst meshes + sun mote + fire nova + Sting's grip diffuse + 7 gold + 3 ornament textures + 3 palettes (in Patch Collection) | `0x800–0x830` |
| [`ArgentVerdict`](ArgentVerdict.md) | `Zenderal - Argent Verdict.esp` + its own mesh (a spiked gauntlet gripping the head's stake: scale-mail palm, upright telescoping wrist lames, thorny vines and roses) + 7 generated textures + the Smite's generated assets (in Patch Collection) | `0x800–0x860` (`0x802`, `0x806`–`0x80B`, `0x80D`–`0x844`, `0x848`–`0x84A`, `0x84C`–`0x84E`, `0x85E` retired; final 2026-11-15, the hand head and older Smites removed; Smite v3: every 2 light-attack hits light one of 4 tiny rune-circle motes on the knuckles, a power attack with all 4 and 20 Mana calls Kittytail's Absolution beam down from the sky on up to 4 enemies near the player, each scattering 4 Smite orbs in white and black) |
| [`OwlBow`](OwlBow.md) | `Zenderal - Owl Bow.esp` (Snowfall in game) + 3 `.pex` + generated mesh (Real Bows' Daedric bow in silver, talons + feathers at the tips, glowing string), 4K textures, ice arrow models and snowfall art (in Patch Collection): a bow that needs no arrows, slows, and sometimes freezes weak enemies | `0x800–0x81D` |
| [`Caldera`](Caldera.md) | `Zenderal - Caldera.esp` + its own mesh (a sledge-block forge hammer whose cracks hold molten lava, on a short thick Noble Armory handle, its pommel and collar in the same iron) + shockwave ring + small-volcano mesh + 11 generated textures + the curator's 3 sounds (in Patch Collection) | `0x800–0x81E` (burning hits; flames on the head that grow with the charge; the head starts whole, cracks open at the 2nd light-attack hit and 8 fill them with lava in four steps; a power attack on a full charge, hit or miss, spends 20 Mana and erupts on the ground under the enemy swung at, or in front of the player (a ray, ZenProphecyRage.dll 1.12.0): Fire Storm's ring of fire, then Apocalypse's Volcano for 6 s with five small volcanoes round it (weak bombs, for show), damage by Elementalism, with the curator's eruption and lava-river sounds) |
| [`PerpetuumTheaterEVGATFix`](PerpetuumTheaterEVGATFix.md) | `Zenderal - Perpetuum Theater EVGAT Fix.esp` | none (overrides only) |
| [`EppiRivervilleCobbleRemoval`](EppiRivervilleCobbleRemoval.md) | `Zenderal - EPPI Riverville Cobble Removal.esp` | none (overrides only) |
| [`LastWatchTrapdoorFix`](LastWatchTrapdoorFix.md) | `Zenderal - Last Watch Trapdoor Fix.esp` | none (overrides only) |
| [`NoLightningFlash`](NoLightningFlash.md) | `Zenderal - No Lightning Flash.esp` | none (overrides only) |
| [`DarkValleySunFix`](DarkValleySunFix.md) | `Zenderal - Dark Valley Sun Fix.esp` | none (overrides only) |
| [`Levelsystem21Cleanup`](Levelsystem21Cleanup.md) | `Zenderal - 2.1 Levelsystem Cleanup.esp` | none (overrides only) |
| [`QyraIslandEditorIdFix`](QyraIslandEditorIdFix.md) | `Zenderal - Qyra Island EditorID Fix.esp` | none (overrides only) |
| [`UnresolvedRefsCleanup`](UnresolvedRefsCleanup.md) | `Zenderal - Unresolved References Cleanup.esp` | none (overrides only) |
| [`IronGolemClean`](IronGolemClean.md) | generated cleaned `mihailirongolem.esp` (not committed) | none |
| [`BiggieTraits171`](BiggieTraits171.md) | generated HEDR 1.71 `Biggie Traits.esp` (not committed) | none |
| [`KataAffinities21`](KataAffinities21.md) | `Zenderal - KataPUMB Affinities 2.1.esp` + `_00E_AffinityControl.pex` | none (one override) |
| [`LostOneSalletFix`](LostOneSalletFix.md) | *(generated mesh, not committed)* | none |
| [`LostOnesDismembering`](LostOnesDismembering.md) | `Zenderal - Lost Ones Dismembering.esp` + DF JSON + generated meshes | `0x800–0x832` |
| [`FrostSpiderMotherFix`](FrostSpiderMotherFix.md) | `Zenderal - Frost Spider Mother Fix.esp` | none (one override) |
| [`MaceSpeed`](MaceSpeed.md) | `Zenderal - Mace Speed.esp` | none (overrides only) |
| [`StealthTuning`](StealthTuning.md) | `Zenderal - Stealth Tuning.esp` | none (overrides only) |
| [`ArmorBalance`](ArmorBalance.md) | `Zenderal - Armor Balance.esp` | none (overrides only) |
| [`GrassBounds`](GrassBounds.md) | `Zenderal - Grass Bounds.esp` | none (overrides only) |
| [`TreeLOD21Match`](TreeLOD21Match.md) | *(generated 3D tree LOD models, not committed)* | none |
| [`OldCemeteryCryptFix`](OldCemeteryCryptFix.md) | `Zenderal - Old Cemetery Crypt Fix.esp` | none (one override) |
| [`MusketHandling`](MusketHandling.md) | `ZenMusketHandling.dll` + `.ini` | none (no plugin) |
| [`ZarAhTextureFix`](ZarAhTextureFix.md) | *(copied textures, not committed)* | none |
| [`ArkGateSiegeFix`](ArkGateSiegeFix.md) | `Zenderal - Ark Gate Siege Fix.esp` + 2 scripts (**Enderal 2.0 release only**) | `0x800–0x801` |
| [`GroundCoverAlphaFix`](GroundCoverAlphaFix.md) | *(generated meshes, not committed)* | none |
| [`PusBeetleFixes`](PusBeetleFixes.md) | `Zenderal - Pus Beetle Fixes.esp` + generated skeleton | none (one override) |
| [`OCPASecondKey`](OCPASecondKey.md) | `ZenOCPASecondKey.dll` + ini | none (no plugin) |
| [`TraitsRework`](TraitsRework.md) | `Zenderal - Traits.esp` | `0x800–0x88F` (`0x800–0x843`, `0x870–0x878`, `0x880–0x881` used) |
| [`PerkOverhaul`](PerkOverhaul.md) | `Zenderal - Perk Overhaul.esp` + `ZEN_PO_BladeMasterCritHealSC.pex` | `0x800–0x8FF` (`0x800–0x801` used) |
| [`Goblins`](Goblins.md) | `Zenderal - Goblins.esp` + `.pex` + generated meshes; `Zenderal - Goblins Dismembering.esp` + DF JSON + generated meshes | `0x800–0xB29`; Dismembering `0x800–0x836` |
| [`EnemyDensity`](EnemyDensity.md) | `Zenderal - Enemy Density.esp`: 922 placed enemies in 187 groups (Fogville goblins/Arps, Whisperwood undead hordes, six more regions) | `0x800–0xD9B` |
| [`StancesNoIcon`](StancesNoIcon.md) | `Zenderal - Stances No Icon.esp` | none (overrides only) |
| [`KnightOfThePath`](KnightOfThePath.md) | `Zenderal - Knight of the Path.esp` + 25 meshes copied from ERA (not committed) | `0x800–0x813` |
| [`ReadTheRoomEnderal`](ReadTheRoomEnderal.md) | `Zenderal - Read the Room Enderal.esp` | none (one override) |
| [`BloodyCritSound`](BloodyCritSound.md) | `Zenderal - Bloody Crit Sound.esp` + 1 loose `.wav` (not committed) | none (one override) |
| [`LevelUpSound`](LevelUpSound.md) | `Zenderal - Level Up Sound.esp` + 1 loose `.wav` (not committed) | none (one override) |
| [`ZenKeyTrace`](ZenKeyTrace.md) | `ZenKeyTrace.dll` | none (no plugin) |
| [`CastingBarAE`](CastingBarAE.md) | `CastingBar.dll` (zax's Casting Bar rebuilt for 1.7.104) | none (no plugin) |
| [`AspectLayout`](AspectLayout.md) | `_ZenAspectLayout.dll` + ini; layout sets generated (not committed) | none (no plugin) |
| [`SilvergroveStoneWalls`](SilvergroveStoneWalls.md) | *(generated meshes + textures, not committed)* | none |
| [`SPRPBRTweaks`](SPRPBRTweaks.md) | *(generated PGPatcher JSONs, not committed)* | none |
| [`TerrainParallaxShadowDistance`](TerrainParallaxShadowDistance.md) | *(generated Bottled Shaders `.hlsli`, not committed)* | none |
| [`HighPolyDefaultHeads`](HighPolyDefaultHeads.md) | `Zenderal - High Poly Default Heads.esp` | none (18 overrides) |
| [`UnskippableCinematics`](UnskippableCinematics.md) | *(7 recompiled SureAI scripts)* | none (no plugin) |
| [`TestingCheats`](TestingCheats.md) | `Zenderal - Testing Cheats.esp` + 2 scripts | `0x800–0x804` |
| [`CallCompanions`](CallCompanions.md) | `Zenderal - Call Companions.esp` + 2 scripts | `0x800–0x803` |
| [`LostOneArcherAmmo`](LostOneArcherAmmo.md) | `Zenderal - Lost One Archer Ammo.esp` | none (overrides only) |
| [`SteaminTWoEWeatherList`](SteaminTWoEWeatherList.md) | *(generated `_weatherlist.ini`, not committed)* | none |
| [`CreatureRagdollFix`](CreatureRagdollFix.md) | Pandora patch `zragfix`, human `0_master` contact edit + draugr get-up matcher start event | none (no plugin) |
| [`ZenRagdollTrace`](ZenRagdollTrace.md) | Testing tool: SKSE logger of ragdoll/get-up graph events and state | none (no plugin) |
| [`AirborneGetUpFix`](AirborneGetUpFix.md) | `ZenAirborneGetUpFix.dll`: holds mid-air `GetUpBegin` until the ragdoll settles | none (no plugin) |
| [`DFSlowTimeGuard`](DFSlowTimeGuard.md) | `ZenDFSlowTimeGuard.dll`: stops DF's slow-mo reset cancelling Seismic Stomp's SlowTime | none (no plugin) |
| [`SkeletonRagdollFix`](SkeletonRagdollFix.md) | generated loose `skeletons.hkx`: skeleton ragdoll limbs bend | none (no plugin) |
| [`IEDPistolHolsters`](IEDPistolHolsters.md) | IED ExtraGearNodes file + generated IED export: pistols placed apart from staves | none (no plugin) |
| [`ControllerLayout`](ControllerLayout.md) | `Zenderal - Controller Layout.esp` + `ZEN_ControllerLayout.pex` + every controller/keybind config file | `0x800` |
| [`CollisionMoppFix`](CollisionMoppFix.md) | 18 generated meshes, `Zenderal - Collision MOPP Fix`: Enderal's broken MOPP branches closed (SkyParkour `int3` crash), and leaf keys past a compressed mesh dropped (aim-ray crash at `+10E675B`, desert palms) | none (no plugin) |
| [`ConvexPlanesFix`](ConvexPlanesFix.md) | 29 generated meshes, `Zenderal - Convex Planes Fix`: zero-normal convex hulls (JS Cages etc.) rebuilt — Ark bank vault stack-overflow crash | none (no plugin) |
| [`OxygenMeterLoadFix`](OxygenMeterLoadFix.md) | patched `oxygenMeter2.dll`, MO2 mod `Oxygen Meter 2 - Load Screen Fix (Zenderal)`: null-player check, the loading-screen crash at `+0x16FC3` | none (no plugin) |
| [`CoreImpactRemovedTargetFix`](CoreImpactRemovedTargetFix.md) | patched `CoreImpactFramework.dll`, MO2 mod `Core Impact Framework - Removed Target Fix (Zenderal)`: a projectile hit on an already torn-down actor leaves instead of calling `IsBlocking(null)` | none (no plugin) |
| [`FHRFirstPerson`](FHRFirstPerson.md) | generated OAR mod `Zenderal - FHR First Person`: FHR 2.4 directional attacks + parry in first person on SIGMA's clips | none (no plugin) |
| [`LSdFHighStance`](LSdFHighStance.md) | generated OAR mod `Zenderal - Le Sentiment du Fer High Stance`: Le Sentiment du Fer (SkySA) converted to MCO as the Stances High stance (F1), FHR's special attacks left to FHR. **Shelved 2026-11-10** for the Nordic pack | none (no plugin) |
| [`StanceMovesets`](StanceMovesets.md) | `Zenderal - Stance Overlays` (OAR `user.json` only) over 11 untouched Nexus mods: F1 Nordic pack + Elden Sword + Lothric Fighter, F2 Desert pack + Elder Creed + Muay Thai, F3 Imperium pack + Realistic Mercenary + Vanargand Low Stance + Kick Boxing; FHR's special attacks left to FHR; `02-verify` checks all three stances | none (no plugin) |
| [`FirstPersonFistCombo`](FirstPersonFistCombo.md) | Pandora-native patch `zfistcombo`: first-person fists chain right/left hooks on left click alone (Attack_MCO's `attackStart` chain waited for a `weaponSwing` the fist clips never send); fist power attack from a left hook. Needs a Pandora run | none (no plugin) |
| [`FirstPersonUnarmedStances`](FirstPersonUnarmedStances.md) | `Zenderal - 1P Unarmed Stance Overlays` (OAR `user.json` only) over 3 untouched Nexus mods: first-person fists F1 JellyFishFP (un)armed, F2 CFPAO's unarmed set, F3 First-Person Boxing; SIGMA Fisting stays the no-stance set and fills gaps. `Zenderal - JellyFish Unarmed Sounds.esp` gives JellyFish's punch sound name Audio Overhaul's vanilla swing (no Sound Reprisetory) | `0x800` (sounds plugin) |
| [`ZenParryTrace`](ZenParryTrace.md) | `ZenParryTrace.dll`: testing tool, logs FHR's parry chain for the player | none (no plugin) |
| [`WolfMountTurning`](WolfMountTurning.md) | `Zenderal - Wolf Mount Turning.esp`: Father Shadow (the Shadow of Transience wolf mount) turns when ridden again; EGO's wolf movement types have turn-while-moving 0, the mount race gets its own override with the stock 360 °/s | none (overrides only) |
| [`ZenMountTrace`](ZenMountTrace.md) | `ZenMountTrace.dll`: testing tool, logs a ridden mount's heading, rotation speed, turn graph variables and the player's input (Father Shadow, the Shadow of Transience wolf mount, won't turn) | none (no plugin) |
| [`FHRDirectionalStripFix`](FHRDirectionalStripFix.md) | `Zenderal - FHR Directional Strip Fix.esp`: side attacks strip FHR's empowered-attack arrows (1P heavy strips; EGO's stagger yields the hit-spell slot) | none (overrides only) |
| [`FHRDirectionalFrequency`](FHRDirectionalFrequency.md) | `Zenderal - FHR Directional Frequency.esp` + generated OAR `user.json`: enemies use FHR's side attacks (10% → 25% per side) and charge its arrows (light 10 → 30%, heavy 15 → 40%) more often | none (overrides only) |
| [`FemaleCrossbowAimWalk`](FemaleCrossbowAimWalk.md) | generated OAR mod `Zenderal - Female Crossbow Aim Walk`: female characters aim muskets/crossbows on the vanilla walks (no W+A turn) | none (no plugin) |
| [`PistolRamrodReload`](PistolRamrodReload.md) | `Zenderal - Pistol Ramrod Reload.esp` (12 ANIO, arm quest, 2 SNDR, 1 GMST) + generated OAR clips/props, MO2 mod `Zenderal - Pistol Ramrod Reload`, Pandora patch `zpistolreload`: our own ramrod reload after a pistol shot (either hand, other hand empty; third and first person) | `0x800–0x80C` |
| [`ZenBoneTrace`](ZenBoneTrace.md) | `ZenBoneTrace.dll`: testing tool, logs the player's 3P arm bones every frame after a spell-fire, to diff against a clip | none (no plugin) |
| [`CompassNavigationOverhaulFork`](CompassNavigationOverhaulFork.md) | rebuilt `SKSE/Plugins/CompassNavigationOverhaul.dll`, copied into the third-party mod `Compass Navigation Overhaul - Enderal Patch` | none (no plugin) |
| [`FogWood`](FogWood.md) | `Zenderal - Fog Wood.esp` (full plugin; + scripts, to come) | `0x800–0x337A` |
| [`FogWoodDev`](FogWoodDev.md) | `Zenderal - Fog Wood Dev.esp` (ESL; the curator's own, never shipped) | `0x800` |
| [`EsmeDressStatic`](EsmeDressStatic.md) | **no plugin**: MO2 mod `Zenderal - Esme Dress Static`, Pretty's Hunter cuirass + hood (Fuse00 Adventurer meshes) with FSMP's marker disabled, so Esme's dress stops exploding | none |
| [`MalphasBlessingUnderwear`](MalphasBlessingUnderwear.md) | **no plugin**: MO2 mod `Zenderal - Malphas' Blessing Underwear`, MB's nude UNP female body with CBBE's Bra/Panty fitted and spliced in (Calia/Lishari stripped by MQ11a/MQ10b scripts showed naked) | none |
| [`RhalataMaskChinFix`](RhalataMaskChinFix.md) | **no plugin**: MO2 mod `Zenderal - Rhalata Mask Chin Fix`, Pretty's Rhalata Voice masks bulged out where a wearer's face clipped through (the First Seer's chin) | none |
| [`PrologueRopeFix`](PrologueRopeFix.md) | *(no plugin — one recompiled script, live copy in Patch Collection)*: prologue ship's "Find a rope" scene gets a watchdog + trace so the AI-driven player cannot stay frozen | _(none)_ |
| [`PullThroughShadowsFix`](PullThroughShadowsFix.md) | *(no plugin — one recompiled Triumvirate script, live copy in Patch Collection)*: Pull Through Shadows teleports the target instead of a TranslateTo that failed, crept or lagged | _(none)_ |
| [`JesparLeanFix`](JesparLeanFix.md) | `Zenderal - Jespar Lean Fix.esp`: The Word of the Dead's last scene, Jespar's lean marker `10A759` moved out of the dead pine Happy Little Trees thickened | _(none)_ |
| [`EVGATShipwreckFix`](EVGATShipwreckFix.md) | `Zenderal - EVGAT Shipwreck Fix.esp`: EVG Animated Traversal's climb set by the Galleon Wreck disabled (it climbed a wreck Ships of the First Vassals sinks) | _(none)_ |
| [`ElixirRatTailFix`](ElixirRatTailFix.md) | `Zenderal - Elixir Rat Tail Fix.esp`: The Elixir and its recipe ask for a rat tail, the item the quest counts (Enderal Food & Harvest renamed it) | _(none)_ |
| [`WerewolfComboFix`](WerewolfComboFix.md) | *(no plugin — Pandora patch `zwwcombo` in Patch Collection)*: werewolf claw swings pressed after `AttackStop` chain again (Precision Creatures made that transition's condition `(IsAttacking) && (Tits)`, never true) | _(none)_ |
| [`EventualityWeaponFix`](EventualityWeaponFix.md) | *(no plugin — one recompiled script, `_00E_FS_NQ01_Functions`)* | A Drop in an Ocean: the killed player copy's dropped weapons can no longer be picked up (duplicate weapons). Unverified in game |
| [`MQ16YuslanKneelFix`](MQ16YuslanKneelFix.md) | *(no plugin — one recompiled script, live copy in Patch Collection)*: The Shards of Order, Part II: watchdog + trace for the corpse scene's wait on Yuslan kneeling | _(none)_ |
| [`MQ17GeneratorGunFix`](MQ17GeneratorGunFix.md) | *(no plugin — one recompiled script, live copy in Patch Collection)*: final-boss generators count gun hits on themselves, not only on their hit boxes | _(none)_ |
| [`HUDBannerFix`](HUDBannerFix.md) | **no plugin**: MO2 mod `Zenderal - HUD Banner Fix`, Vel'dun's `hudmenu.swf` with a watchdog that clears a shout/quest banner stuck after a menu | none |
| [`MalphasFixesMerge`](MalphasFixesMerge.md) | `Zenderal - Malphas Fixes Merge.esp`: NAUT1CAY's Malphas' Blessing - Fixes merged onto the 7 NPCs EGO and Malphas' EGO patches edit | none (overrides only) |
| [`EVGModestyOff`](EVGModestyOff.md) | **no plugin**: MO2 mod `Zenderal - EVG Modesty Off`, 4 OAR `user.json` disabling EVG Conditional Idles' Modesty walks | none |
| [`FHRFistSCAROff`](FHRFistSCAROff.md) | **no plugin**: one OAR `user.json` in Patch Collection switching off For Honor Reforged's SCAR data for unarmed NPCs, which left them unable to start attacks | none |
| [`VeldunFuturaFont`](VeldunFuturaFont.md) | **no plugin**: MO2 mod `Zenderal - Vel'dun Futura Font` (`Interface/fontconfig.txt`): Vel'dun UI's menus back on Futura Book BT (its OII 3 beta patch maps them to Lato) | none |
| [`ResponsiveGroundsEnderal`](ResponsiveGroundsEnderal.md) | **no plugin**: MO2 mod `Zenderal - Responsive Grounds Enderal` (`SKSE/Plugins/ResponsiveGrounds.json`): Responsive Grounds' per-texture settings for Enderal's sand, beaches, dry ground, paths and desert rock | none |
| [`EnderalTogether`](EnderalTogether.md) | **testing only**: Skyrim Together Reborn (upstream `dev`) + the Enderal Together fork's Enderal changes + Zenderal fixes, as MO2 mod `Zenderal - Enderal Together (testing)` in profile `Ultra - Co-op (testing)` | none |
| [`ArcaneFeverGauge`](ArcaneFeverGauge.md) | `Zenderal - Arcane Fever Gauge.esp` + 2 scripts + widget `Interface/exported/widgets/zenderal/arcanefever.swf` + MCM Helper page: Arcane Fever as a round gauge right of the Health/Mana bars (TrueHUD's), with a hide hotkey and optional fade-out | `0x800–0x801` |
| [`EnemyThreat`](EnemyThreat.md) | `Zenderal - Enemy Threat.esp` + 2 scripts + SPID ini: enemies scale with Prophecy points earned (up to +25% damage dealt, −30% taken at 30); the 91 `ActorTypeBoss` NPCs take half damage, deal +30%, have 3× poise and a stagger lockout, and enrage/roar/call 2 adds at half health. Owns EGO's `XionStagger 001D16` | `0x800–0x80E` |
| [`BloodSpurtFreezeFix`](BloodSpurtFreezeFix.md) | *(no plugin — one recompiled script, live copy in Patch Collection)*: Enhanced Blood Textures' `zbloodnpc` (DF patch copy) without its 12 zero-direction blood spurts, which froze Fog Wood fights (engine ray-grid loop under `PlayImpactEffect`). Generated | _(none)_ |
| [`NpcBubbleWards`](NpcBubbleWards.md) | `Zenderal - NPC Bubble Wards.esp`: the 9 NPC ward spells use Levin's Enderal Spell Ward Rework's fire-and-forget bubble, like the player's. Generated | none (overrides only) |
| [`LegendaryEnemiesTomeFix`](LegendaryEnemiesTomeFix.md) | `Zenderal - Legendary Enemies Tome Fix.esp`: Legendary Enemies Enhanced's 5 spell-tome reward lists minus the 52 tomes EGO retired. Generated | none (overrides only) |
| [`PrettyFineBootsFix`](PrettyFineBootsFix.md) | `Zenderal - Pretty Fine Boots Fix.esp`: men's Fine Boots 02 use Pretty's own knee boots, so the shins show. Generated | none (overrides only) |
| [`ScarlettNightHoodFix`](ScarlettNightHoodFix.md) | `Zenderal - Scarlett Night Hood Fix.esp`: the Eye of the Scarlett Night is Enderal's set hood again (Beard Mask Fix had made it Skyrim's Ancient Shrouded Cowl). Generated |
| [`QuickLootQuestContainers`](QuickLootQuestContainers.md) | *(no plugin — `QuickLootIE.json` in Zenderal - Settings)*: quest containers QuickLoot must not loot (FS_NQ07 mound, MQ06 chest). Generated | _(none)_ |
| [`ProphecySets`](ProphecySets.md) | `Zenderal - Prophecy Armor Sets.esp` + `ZPS_BannerRallyEffect.pex`: one unique armor set per Prophecy tree (Lightborn Penitent, Banner-Bearer, Bloodsworn, Powder Duelist, Starseer Ranger, Grovewarden, Veilwalker, Dust Pit Brawler, Eclipse, Starling Tinker) on ten third-party armor mods' meshes (their plugins unticked), with Enderal's own set script; each set's last tier strengthens its tree's talents through Prophecy's set counters `0xB7B–0xB85` (records, Rage DLL 1.14.0, Darkness DLL 1.6.0). Laid out in dungeon cells from 2026-11-19; since 2026-12-07 each set drops from a unique endgame boss (14 bosses, their EGO NPC records owned, only DeathItem changed; the placed refs retired); since 2026-11-20 the Starling Tinker is Starling gold with its own texture sets and a gold boot trim instead of fur. 2026-11-29: Sorcery = Desert Trader, Druidic = Flora Druid, Rage = Wild Boar Hunter + Gorm light variant, a Necromancy set (Deathbinder, Ebonwraith, own belt texture) and the Vanguard (Fluted Armor, no tree, stamina/damage); 12 sets, 77 pieces. Generated | `0x800–0xAF0`, `0xB00–0xBBF`, boss loot `0xBC0–0xBCD` |
| [`PathlessHand`](PathlessHand.md) | `Zenderal - Pathless Hand.esp` + 11 `.pex`: thieves' guild questline in Ark's Undercity; built: the hideout The Honest Penny (phase 2; a copy of The False Dog since 2026-11-21), the intro and trial (phase 3), Halfcrown's five radiant jobs (phase 4), repeating without end; dialled back 2026-12-06 to just that (purge rumours off, `STORY_RUMOURS`); design for later: the purge, hunt and pardon | `0x800–0x9D5`, Penny copy `0xC00–0xDC1`, dialogue to `0xB61` |
| [`Necromancers`](Necromancers.md) | `Zenderal - Necromancers.esp`: the Ebon Covenant, renegade Phasmalist necromancers in robes and death knights in plate (Ebonwraith - Dark Knight's and the Eclipse Mage Outfit's meshes under our own records on EGO's ladder, belts repainted for the missing CC texture; none of the Deathbinder's pieces), allied with the undead (members also in UndeadFaction), in 31 ritual camps across Vyn at four tiers set by the surrounding level. Generated | `0x800–0x9FF`, refs `0xA00–0xD66` |
