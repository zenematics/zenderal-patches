# Record ownership and load/rerun rules

**Whichever Zenderal plugin overrides a contested record owns it alone.** A second plugin of ours touching the same
record silently wipes the first one's entries. Before overriding anything, look here, then grep `src/` and
`arch-docs/patches/` for the FormID: this table lists the records declared as owned, not every record our patches
override.

When a patch takes ownership of a record, add it here and in the patch's own *Current summary*.

## Owned records

| Record | Owner |
|---|---|
| Hogwarts in Skyrim's 8 wand WEAPs `0x894-0x8A2:Dovapotter.esp`, its spells Glacius `0x80A`, Glacius Maxima `0x811`, Descendo `0x83E`, Deprimo `0x841`, Gelida Tempore `0x824`, WindStaggerArea `0x8CF`, DiabolicaStaggerArea `0x8B8`, Reflect `0x849`, the two full-charge damage spells `0x850`/`0x851`, and MGEFs DescendoFF `0x83F`, DeprimoFF `0x840`, LevicorpusDescendoFF `0x842` | [SorceryWand](SorceryWand.md) (load after `Dovapotter.esp`; the overlay mod sorts ABOVE `Hogwarts in Skyrim` for its shadow ini). Prophecy's wand gift resolves `Dovapotter.esp` at runtime: no master, no load-order rule between the two |
| **Vendors, loot, recipes** | |
| Vendor chests `102AD5`, `118050`, `05BCD6` (keep each `*_CustomMerchandise` hook) | [KataFixes](KataFixes.md) |
| Sura's chest `05BCD7` | [SuraClaymoreFix](SuraClaymoreFix.md) |
| The four `_00E_SpellBooksLoot*` lists, `02E_Scrolls 0905A5`, trader lists `_00ETraderSpellBooksLevelB/C/D`, EGO's `_00E_FS_Forbidden_TraderSpellBooks_A-D`, Emberlord's 3 sell-all lists, `ZP_Apoc_Tomes_R050/R075/R100`, `ZP_Apoc_Scrolls` | [MagicPatches](MagicPatches.md) |
| The quest merchants' lists: Sunwright `000A06`/`000A07`, Talia `000D64`/`000D65`, Isra `000B04`/`000B05`; seven of their quests' reward topics | [MasterTomesPatch](MasterTomesPatch.md) |
| Torius' `000810` and Aurora's `000813` lists: written by Magic Patches, overridden without their Master tier by | [MasterTomesPatch](MasterTomesPatch.md) |
| Undercity market: the door `0CC545` and its stall's signs `0EEDA4`/`0EEDA5` | [MasterTomesPatch](MasterTomesPatch.md) |
| The 53 buff spells in `src/MagicPatches/tools/35-buff-fever.py` (Divine Shield, Blessing of Life, Kata's shields and mantras...) | [MagicPatches](MagicPatches.md) |
| Every Adept, Expert and Master spell tome in `src/MagicPatches/tools/tome-prices.json` (`BOOK`, 414 records): change prices there, not in another patch | [MagicPatches](MagicPatches.md) |
| Magic merchants' hooks `0302D4`, `0302D5`, `0302E3`, `0302ED`, `0302F0`, `0302F1`, `0302F4`, `0302F7`, `0302FE` and chests `01E893`, `024A7C`, `1C1E79`; Psionics stash `4C0D60:Triumvirate` | [MagicPatches](MagicPatches.md) |
| Legendary Enemies' `LEE_RewardSpellTome_L01`–`L40` (`000F52`–`000F56`) | [LegendaryEnemiesTomeFix](LegendaryEnemiesTomeFix.md) |
| The 16 `TVR_Tomes_Litem_*` lists holding granted spells' tomes | [Prophecy](Prophecy.md) |
| The 14 `0?E_Beute*`/`Kampfitems` chest-loot lists, Loop's 8 gun recipes, the pack's 5 pistol recipes, blueprint list `137A06` | [FlintlockOverhaul](FlintlockOverhaul.md) |
| The Elixir quest `01C82F:FS`, Mirell's recipe `01C84E` | [ElixirRatTailFix](ElixirRatTailFix.md) |
| Fuse00's 4 Adventurer ARMO + 4 recipes, Grievous Rose's recipe `000813`, Soldier Cuirass `000810:Pretty Pyrean Armory.esp` | [ArmorBalance](ArmorBalance.md) |
| **Races, NPCs, combat styles** | |
| Playable races `013746`/`013748` and old `033899`/`033898`; the ARMAs that lost 2.1's races (4 EGO-won, 16 mod-defined); ingredients Sheer Cap `04DA23` and Whisperweed `034934` | [EGO21Compat](EGO21Compat.md) |
| Qyranian racial ability `01EC66` | [HalfStarlingDS](HalfStarlingDS.md) |
| Jespar `018A9A` | [JesparMerge](JesparMerge.md) |
| Princess Aïsolôn `1003C5` | [StingAndRise](StingAndRise.md) |
| The 14 set bosses' NPC records (DeathItem only) | [ProphecySets](ProphecySets.md) |
| Lost Ones Revised - EGO Patch's 8 records, 11 skeleton archers, `csDraugrMissile 038A23`, `csDraugrMelee 000D0D` | [LostOneArcherAmmo](LostOneArcherAmmo.md) |
| Wolf mount race `0450F7` | [WolfMountTurning](WolfMountTurning.md) |
| Force of Nature's race `000837:Triumvirate` | [Prophecy](Prophecy.md) |
| Dismembering Framework's 5 draugr + 18 wolf body-cap ARMAs | [LostOnesDismembering](LostOnesDismembering.md) |
| Tunic addon `138036` | [MaleTunicFix](MaleTunicFix.md) |
| The Eye of the Scarlett Night `0E1F17` | [ScarlettNightHoodFix](ScarlettNightHoodFix.md) |
| **Perks, spells, effects** | |
| Each reworked class PERK and its Hero Menu MESG (change both) | [PerkOverhaul](PerkOverhaul.md) |
| `Traits_AbilityList 000002:Biggie Traits.esp` | [TraitsRework](TraitsRework.md) |
| `AffinityControl 01597B` | [KataAffinities21](KataAffinities21.md) |
| Triumvirate's Nightblade proc `335B4F` + its 6 effects, buff `335B49`, Draining Shroud `31C5BE`/`31C5C0`, Shadow Dance's dash MGEFs, totem MGEFs `3BE79E`/`3C89CF`/`35E36C` | [Prophecy](Prophecy.md) |
| Eldritch Blast `19B465`/`419B32`, `ZP_FlintlockWeapons 000802` | [ReversalShadow](ReversalShadow.md) |
| The 9 NPC ward spells (`013018`, `072319`, `0211F0`, `07231B`, `048013`, `047FF5`, `00F4F9`, `00F4FA`, `00F4FD`) | [NpcBubbleWards](NpcBubbleWards.md) |
| Night Eye `000875`, `06B10C` | [NightEyeShaderFix](NightEyeShaderFix.md) |
| EGO's `XionPowerStagger 001DBD`, Reforged Directional Combat's dispel perk `00082C` | [FHRDirectionalStripFix](FHRDirectionalStripFix.md) |
| Reforged Directional Combat's arrow effects `801`/`802`/`804`/`805` | [FHRDirectionalFrequency](FHRDirectionalFrequency.md) |
| EGO's `XionStagger 001D16` | [EnemyThreat](EnemyThreat.md) |
| EGO's chaurus spit `06F6FE` | [PusBeetleFixes](PusBeetleFixes.md) |
| Attack_MCO's `0870D6`, `0E3F3D` | [MCODirectionalPowerAttacks](MCODirectionalPowerAttacks.md) |
| Kittytail's Penance/Retribution spells `0x81F`, `0x86B`, `0x869`, `0x86A` in `Ghostlight.esl` | [Necromancers](Necromancers.md) |
| **World, weather, sound, settings** | |
| 32 TWoE weathers Enderal ships without a sun | [DarkValleySunFix](DarkValleySunFix.md) |
| Meditation worldspace's 18 cell headers | [MeditationWaterFix](MeditationWaterFix.md) |
| Cell headers `001460` / `001F20` / `14B5A2` + `128CCF` (and its door `14B73D`) | [AncientRuinsWaterFix](AncientRuinsWaterFix.md) / [ReversalShadow](ReversalShadow.md) / [ClockworkThunder](ClockworkThunder.md) |
| Interior cell headers `028E8B`, `0A5894`, `028441`, `043DEF` | [VeiledWomanStatues](VeiledWomanStatues.md) |
| EPPI pull bar `0093EC` | [EppiShortcutLeverFix](EppiShortcutLeverFix.md) |
| Myrad topic `12E0EC` and its flight responses | [MyradFlightPrice](MyradFlightPrice.md) |
| The Fat Leoran's sign `152935` | [FatLeoranSignFix](FatLeoranSignFix.md) |
| 535 ore veins, 23 campfires, 6 stream ends, blue carpet `0F9340`, ice hammer `1311F4` | [TextureSwapFixes](TextureSwapFixes.md) |
| Battle music `0773F1` | [NoCombatMusic](NoCombatMusic.md) |
| Crit sound `0C06CE` / level-up sound `057B44` | [BloodyCritSound](BloodyCritSound.md) / [LevelUpSound](LevelUpSound.md) |
| Read the Room's `SafeKeywords 00080A` | [ReadTheRoomEnderal](ReadTheRoomEnderal.md) |
| Immersive Interactions' `AR_hugspouse 04252B` | [CompanionHugFix](CompanionHugFix.md) |

## Forms other plugins or DLLs read by ID: never move

| Form | Read by |
|---|---|
| Prophecy's `ZP_SetCount_* 0xB7B–0xB85` | Rage and Darkness DLLs, the turret script, ProphecySets |
| Prophecy's Bladestaff keyword / attunement `0xB95`, `0xB97`, `0xB9E–0xBA0` and wand talent `0xC6D` | ProphecySets' `ZPS_EclipseWardEffect` |
| Prophecy's `0xB21` | the Flintlock reload script (hardcoded) |
| Prophecy's `ZP_SmiteEmpowered 0xB87` | Relentless Sword |
| Fog Wood's and Pathless Hand's INFO IDs | voice file names carry them |

Retired FormIDs are never reused; each patch doc lists its own.

## Load-order anchors

- **Vyn worldspace and cell headers form a chain.** Each forwards the previous winner, so inserting or moving one means
  regenerating the ones after it: Last Watch Trapdoor Fix → EPPI Shortcut Lever Fix → Jespar Lean Fix → EVGAT Shipwreck
  Fix (each directly after the one before). Goblins loads right after the last third-party Vyn cell editor, then Goblins
  Dismembering, then Enemy Density. Necromancers loads right before `PG_1.esp`, and Necromancers Hall right after it.
- **Zenderal - Vyn Full Extend.esp** loads after `Occlusion.esp`; rerun it after every DynDOLOD run.
- **Fat Leoran Sign Fix** loads after `PG_1.esp`, which overrides the same sign.
- **Texture Swap Fixes** loads after `AutoBlend.esp` and the skymoji plugins, directly before `PG_1.esp`.
- **2.1 Levelsystem Cleanup** and **Unresolved References Cleanup** belong at the end of the load order.
- **Magic Patches** loads after Apocalypse and Triumvirate, and before Reversal Shadow, Prophecy and Unresolved
  References Cleanup. **Legendary Enemies Tome Fix** loads directly after Legendary Enemies Enhanced, and
  **Master Tomes Patch** directly after Pathless Hand. The three **Master Tomes** quest mods load directly after Magic
  Patches: two of them carry the Vyn worldspace record and must not load after Occlusion or Vyn Full Extend.
- **EGO 2.1 Compatibility** loads after DS Unique Races. Clockwork Thunder, Argent Verdict and Enemy Threat load after
  Prophecy.

## If you change A, rerun B

| Changed | Rerun |
|---|---|
| Apocalypse or Triumvirate (new version) | the Magic Patches chain, ApocalypseNaviFix `01` |
| Magic Patches | MasterTomesPatch `01` and `02`, then Magic Patches `30` (takes Triumvirate's tomes off sale in both), KataFixes `01`, LegendaryEnemiesTomeFix `01` (after its `24`), ReversalShadow `02`, UnresolvedRefsCleanup |
| Prophecy `tools/01` | ProphecyV3 `tools/01-build-layout.py` (its JSON holds every talent description); deploy it with the esp |
| Knight of the Path | ProphecySets `tools/01`, then `02` |
| Master Thief Armor's meshes | PathlessHand `01` (it numbers the jackets' texture swaps from the installed mesh) |
| SMIM's Bee and Barb sign mesh | FatLeoranSignFix `01` |
| Ore, campfire, stream-end or carpet meshes; AutoBlend; the skymoji plugins | TextureSwapFixes `01` -> `02`, then PG Patcher |
| Goblins `02` + `03` | EnemyDensity `01` + `02` |
| Flintlock Overhaul's weapon list, or Magic Patches | ReversalShadow `02` |
| Flintlock Overhaul `06` (musket ADS) | its `09` → `10` → `11` → `12`, MusketHandling `01` (barrel lines), ClockworkThunder `05` |
| PistolRamrodReload `01` / `04` | its `07` and `08` |
| Glow Be Gone Redone, or any new carrier shader | StingAndRise `03` (exclusion list) |
| Any winning mesh | PG Patcher, then CollisionMoppFix `01` and ConvexPlanesFix `01` |
| Any grass mesh | GrassLightingFix, GrassBounds `01`, then the NGIO cache |
| A Vyn cell editor | Goblins `02` + `03`, EnemyDensity, Necromancers `02 --revise` → `03`, UnifiedWaterEnderal |
| A master of the two cleanup plugins | Levelsystem21Cleanup, UnresolvedRefsCleanup (`00a` → `00b` → `01`) |
| Any first-person animation, FHR or OAR config | FHRFirstPerson `01` |
