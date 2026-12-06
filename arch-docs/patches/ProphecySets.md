# ProphecySets → `Zenderal - Prophecy Armor Sets.esp`

- **Status:** built and laid out 2026-11-19; Sorcery, Druidic and Rage re-sourced, Necromancy's set and the
  Vanguard added 2026-11-29 ([below](#2026-11-29-re-sourced-sets-necromancy-and-the-vanguard)). The binary reads back
  as intended (Spriggit round trip: rebuilding from the round-tripped YAML gives the same bytes). xEdit not run.
  **Unverified in game.**
- **Shape:** patch, ESL, HEDR 1.7. New records `0x800–0xA7F` (ten sets, `0x40` each), `0xB00–0xB3F` (the eleventh,
  Necromancy) and `0xB80–0xBBF` (the twelfth, the Vanguard); 70 placed pieces `0xA80–0xACF` + `0xB40–0xB55`
  (`REF_MORE` blocks, reserved to `0xB7F`); the Starling Tinker's trim addon and texture sets `0xAD0–0xAE2` (block to
  `0xAEF`); the Deathbinder's belt texture set `0xAF0`; plus twelve interior CELL header overrides copied verbatim from
  their winners (see [Where the sets lie](#where-the-sets-lie-2026-11-19)). One script, `ZPS_BannerRallyEffect`.
- **Masters:** Skyrim.esm, Update.esm, Enderal - Forgotten Stories.esm, `Zenderal - Flintlock Overhaul.esp`,
  `Zenderal - Prophecy.esp`. It loads after both (the masters enforce it). Its only overrides are the ten cell
  headers, each identical to its winner, so its place relative to EVGAT / Occlusioned Dungeons / Dust Pit Revised
  does not matter.
- **Ships in:** its own MO2 mod `Zenderal - Prophecy Armor Sets` (deployed 2026-11-19), ticked in Ultra with its
  plugin right after `Zenderal - Owl Bow.esp` (MO2 had appended it after Vyn Full Extend, which must stay last;
  profile backup `E:/Zenderal-backups/2026-11-19-prophecy-sets-tick/`). The co-op profile gets it when it is
  rebuilt from Ultra. Before the next compile it needs a Wabbajack Include rule or a move into Patch Collection.
- **Needs:** the third-party armor mods below, installed with their own plugins **unticked** (their meshes and
  textures only). It also needs Prophecy's set counters, so it needs a Prophecy build from 2026-11-19 or later.
- **Needs powerofthree's Papyrus Extender** for the Banner-Bearer's rally count (already in the list).
- **Generated** by `src/ProphecySets/tools/01-build-sets.py` from the mods' serialized plugins in
  `reference/mods/<Name>/`. Re-serialize a mod there and rerun the generator after it updates.

## The request

Curator, 2026-11-19: one unique armor set per Prophecy talent tree, made from unisex Nexus armor that is high
quality but not high fantasy (the Landsknecht Set as the example). The sets get new names in Enderal's lore, picked
by the curator, and unique set bonuses. Gorm was first picked for Rage, then replaced by Fluted Armor and its SMP
patch. Necromancy had no set at first (its counter was reserved); it got one on 2026-11-29.

## The sets

The tier I and II bonuses live in this plugin. Each tree's tier III is that tree's own talents getting stronger, so it
lives in Prophecy's records and DLLs (see [Tier III](#tier-iii-the-talent-half)). Piece names follow Enderal's
pattern, "(Set of the X) Helm of the X".

| Tree | Set (curator's name) | Source mod (Nexus SE) | Type | Counted pieces | I (2 pieces) | II (3) | III (4) |
|---|---|---|---|---|---|---|---|
| Faith | Lightborn Penitent | Lifesworn Vestiges (136837) + SMP patch | heavy (curator 2026-11-20; built light the day before) | Helm, Gambeson, Gloves, Boots (+ Cloak) | magic resistance +10% | Light Magic (Restoration) +15% | Smite twice as often; Consecrate Dead heals +50% |
| Glory | Banner-Bearer | Landsknecht Set (198349) | heavy | Helm, Harness, Gauntlets, Sabatons (+ Beret) | Stamina +30 | power attacks cost 20% less Stamina | 3+ enemies within 400 in combat: melee +10% damage |
| Rage | Bloodsworn | Wild Boar Hunter Armor (123933), heavy; Gorm Armor (119257, Fuse00 HDT-SMP) its light variant (2026-11-29) | heavy + light | Horned Helm, Cuirass, Gauntlets, Greaves (heavy) / Ram Helm, Coat, Bracers, Boots (light) (+ Fur Cloak) | Health +30 | below half Health, melee +15% | Rage builds 20% faster (curator's figure) |
| Firearms | Powder Duelist | Inquisitor HDT-SMP (73980) | light | Hat ×4 variants, Coat, Gloves, Boots (+ Cape) | muskets +10% crit chance | pistols and muskets +10% damage | Ricochet Rounds +20% chance |
| Arcane Archery | Starseer Ranger | Scout HDT-SMP (160961) | light | Hood, Jerkin, Bracers, Boots | Mana +30 | bows +10% damage | Arcane Arsenal's elements +50%; Andrasta's Owl drains twice as much |
| Druidic | Grovewarden | Flora Druid (149385) (2026-11-29; was Woodland Wizard Robes) | cloth | Antlered Helm, Bark Cuirass, Gloves, Boots (+ Totem) | Mana regen +20% | Health regen +25%, poison resistance +15% | one more commanded ally; melee attackers take 15% back |
| Shadow | Veilwalker | Master Thief Armor (141700), black | light | Hood, Leathers, Gloves, Boots (+ Mantle, Belt, Scabbard, Knife Sheath) | Sneak 10% more effective | dagger sneak attacks ×1.5 | Darkness gathers 50% faster |
| Martial Arts | Dust Pit Brawler | Adventurer's Tunic (131889), sleeveless red | light | Tunic, Wraps, Boots | unarmed +8, Stamina regen +25% | **(3 pieces)** Iron Fist 15% of Stamina; Invoker every 5th hit | — |
| Sorcery | Eclipse | Desert Trader (182118), the mod picture's palette mix (2026-11-29; was Eclipse Mage Outfit) | cloth | Hooded Scarf / Scarf, Garb, Gloves, Boots (+ Trousers, Mantle (women)) | Mana +40 | Elementalism (Destruction) +10% | Blink Step free; at 50%+ Arcane Fever all spells cost 15% less |
| Gadgets | Starling Tinker | Homebrew Dwemer Armor (185036) | light | Visor / Mask, Rig, Gauntlets, Boots | fire and shock resistance +20% | automatons do 25% less damage to you | Utility Droid heals twice as much; Clockwork Turrets fire 25% faster |
| Necromancy | Deathbinder (our name, 2026-11-29) | Ebonwraith - Dark Knight Armors 2.0 (172689), its robes, + HDT-SMP patch | light | Crowned Hood / Mask, Robes, Gloves, Boots | Health and Mana +20 | Entropy (Conjuration) +10% | A Willing Sacrifice's blasts deal 50% more damage |
| (none) | Vanguard (our name, 2026-11-29) | Fluted Armor SE (106381) + HDT-SMP patch (106791) | heavy | Helm, Fluted Plate, Gauntlets, Sabatons (+ Pauldron, Scarf) | Stamina +40 | Stamina regen +30%, power attacks cost 15% less Stamina | Stamina above half: melee +15% damage |

Armor ratings are EGO's forged-ladder light (15 / 34.5 / 13.5 / 14.5) or heavy (38 / 58 / 32 / 31) values for
head / body / hands / feet; cloth pieces have 0. Extras (in brackets) are clothing with no rating, weight 1 and value
300, and they **do not count** toward the set. Every piece carries `MagicDisallowEnchanting`, as Enderal's own set
pieces do. The Dust Pit Brawler has no helm, so its last tier comes at 3 pieces.

## How it works

- **Enderal's own set script.** Every counted piece runs `_00E_ArmorSetScript`, with `__Config_SetList` (FLST of
  pieces), `__Config_SetBonusesList` (FLST of tier spells), `__Config_SetGlobal` (the counter),
  `ArmorSetListener 0493BF:Skyrim.esm` and `PlayerRef`. The script writes the number of worn pieces into the counter
  (`_00e_armorsetscript.psc` line 81) and holds bonus spell *i* while that number is at least *i* + 2.
- **The counters belong to Prophecy:** `ZP_SetCount_<Tree>`, `0xB7B–0xB85:Zenderal - Prophecy.esp` (Faith B7B,
  Firearms B7C, Gadgets B7D, Shadow B7E, Martial Arts B7F, Glory B80, Rage B81, Druidic B82, Arcane Archery B83,
  Sorcery B84, Necromancy B85). They live in Prophecy, not here, so that Prophecy's own records and DLLs can test
  "set worn" without mastering this plugin, which masters Prophecy. They are fixed IDs, read by ID in both DLLs and
  the turret script: **never move them**. Prophecy's generator writes them (`write_set_counters`) and asserts its
  sequential allocation stays below them.
- **Bonus effects.** Attribute bonuses reuse vanilla `Ench*ConstantSelf` effects with a magnitude, as Enderal's set
  bonuses do. Everything conditional is an ability effect whose `PerkToApply` is a hidden perk (the Traits pattern).
  A tier whose whole text lives elsewhere carries a marker effect, so the description shows in the inventory and
  Active Effects (Skybreaker's pattern).
- **The Banner-Bearer's rally:** `ZPS_BannerRallyEffect` counts living hostile actors within 400 once a second in
  combat (powerofthree's `FindAllReferencesOfFormType`, Prophecy's Surrounded search) and sets a global the perk
  entry tests.

## Tier III: the talent half

| Set | Where | How |
|---|---|---|
| Lightborn Penitent | Smite hit spell `000A66` | two exclusive effects: random < 15 while the counter < 4, random < 30 while ≥ 4 |
| Lightborn Penitent | Consecrate Dead's heal `000A41` | its two restore effects again at half magnitude (15), gated |
| Dust Pit Brawler | Iron Fist `00081F` | a second `ModAttackDamage` entry, +0.05 of Stamina, gated (≥ 3) |
| Starseer Ranger | gun hit spell `000910` | each element's contact damage again at 5, gated |
| Starseer Ranger | owl strike `000985` | the drain effect twice, the second gated |
| Eclipse | Blink Step `000E52:Shatterveil.esp` | blink and sounds need [Mana ≥ 35 **OR** set]; the cost effect needs [Mana ≥ 35 **AND** not set] |
| Starling Tinker | Utility Droid heal `0009AF` | the heal twice, the second gated |
| Starling Tinker | `ZP_ClockworkTurretEffect` | waits `ShootRate × 0.8` between shots while the counter ≥ 4 (global by `GetFormFromFile`) |
| Bloodsworn | `ZenProphecyRage.dll` 1.14.0 | each Rage gain + 0.2, carried as a fraction (1 extra stack every 5 hits) |
| Powder Duelist | `ZenProphecyRage.dll` 1.14.0 | Ricochet chance + 20 |
| Dust Pit Brawler | `ZenProphecyRage.dll` 1.14.0 | Invoker every 5th unarmed hit (else `DRAGONS_BREATH['Every']`, 7) |
| Veilwalker | `ZenProphecyDarkness.dll` 1.6.0 | Darkness fill timer and Draining Shroud ticks ×1.5 |
| Deathbinder | `ZP_WillingSacrificeEffect` (2026-11-29) | blast damage × 1.5 (`SetBonusMult`) while `ZP_SetCount_Necromancy` (`0xB85`, by `GetFormFromFile`) ≥ 4 |

All of these are generated by Prophecy's `tools/01-build-trees.py` (`set_count`, `set_cond`, `set_gate`,
`set_bonus_effects`, `SET_DLL`). The DLLs read the counters and figures from the `sets` / `set` keys of their JSONs,
which the generator writes. Deployed into Patch Collection on 2026-11-19 (backup:
`E:/Zenderal-backups/2026-11-19-prophecy-set-tieins/`).

## The third-party mods

Installed by Claude on 2026-11-19 into Ultra, under the Weapons & Armor separator, with each mod's own plugin left
unticked (profile backup `E:/Zenderal-backups/2026-11-19-armor-install/`, script
`armortools/install_armors.py` in that session's scratchpad). Notes:

- **Woodland Wizard Robes** ships its assets in BSAs that only load with its `.esl` active. The 39 files the set
  uses are extracted loose into the mod folder (the BSAs and the `.esl` are kept, unticked).
- **Master Thief:** only the 3BA-CBBE 4k file is installed. Its men's meshes are byte-identical to the Vanilla 4k
  file's (the two archives differ only in the 12 `_f_` female meshes), so the Vanilla 4k download is not needed and
  would only swap the women's meshes onto the vanilla body.
- **Lifesworn Vestiges:** installed without its `SKSE/`, KID and DESC inis (they distribute its own records).
- **Fluted Armor SE:** its Data root only, without its `esp/` options folder. It left the Bloodsworn on 2026-11-29
  and became the Vanguard. **Woodland Wizard Robes and Eclipse Mage Outfit were disabled** in Ultra the same day
  (no set uses them any more; folders kept). Eclipse Mage Outfit was **re-enabled** that afternoon for
  [Necromancers](Necromancers.md)' casters, below Pretty Enderal Armory: Pretty's copies of six of its textures and
  its SMP XMLs dress Enderal's Fine Robes. The Covenant never wears Ebonwraith's robes, gloves, light boots, crowned
  hood, mask or hooded helmet, so the Deathbinder's look stays this set's own.
- **Installed 2026-11-29** (from the archives already in MO2's downloads, each with a `meta.ini`, own plugins
  unticked; profile backup `E:/Zenderal-backups/2026-11-29-prophecy-sets-swap/`): **Desert Trader** (the 2k main
  file: its men's meshes carry a HIMBO body under the top and HIMBO hands in the gloves), **Desert Trader Vanilla
  Refit** (added the same evening, own MO2 mod directly BELOW Desert Trader so it wins: the same 83 men's files under
  `M/`, 72 of them changed, with the vanilla `MaleUnderwearBody` and hands instead; the clothing shapes and their order
  are identical, so no record or placement changes; the list's men wear Tempered Skins for Males - Dressed Version, a
  vanilla body), **Flora Druid** (its
  plugin also places a chest in Skyrim's Dragonsreach: never tick it), **EBONWRAITH - Dark Knight Armors and Weapons**
  (crafting-only 2.0) + **EBONWRAITH - HDT SMP Patch** (above it in MO2; the belt swap's indices are the SMP meshes'),
  **Wild Boar Hunter Armor** (one mesh for both sexes). Ebonwraith's plugin has seven recipe EditorIDs ending in a line
  break, which Spriggit cannot write as file names: `reference/mods/Ebonwraith` is serialized from a scratch copy with
  those two bytes changed to `__` (lookup only; the installed plugin is untouched).
- **Gorm** was downloaded but not installed at first (dropped for Fluted Armor); it was already installed for the
  Pathless Hand (`Gorm HDT-SMP Armor`) when it became the Bloodsworn's light variant.

These mods ship to players through Wabbajack (downloaded from Nexus). Our plugin only points at their paths and
copies none of their files, as with Pretty's models.

## Where the sets lie (2026-11-19)

The curator chose "placed in the world", picked one cell per set from two shortlists (the first shortlist,
"My picks"), and chose the pieces **laid out** rather than in a chest. Every piece is a placed reference of its armor
record (`0xA80–0xACF`, 8 per set in `SETS` order for the first ten; more blocks of 8 from `0xB40` in `REF_MORE`: the
Deathbinder's, the Bloodsworn's ninth piece, the Vanguard's), lying still (Don't Havok Settle), with no owner (none of
the cells has one). Alternative heads and the cosmetic extras are placed too, so all 70 pieces can be found.

| Set | Cell (in game) | EditorID | Where | Header copied from |
|---|---|---|---|---|
| Lightborn Penitent | Monastery Westgard | `WaldKloster1 09FD56` | floor round the large loot chest `12E1D2` | EVGAT_Enderal.esp |
| Banner-Bearer | Old Borderwatch | `AlteGrenzwachtPart01 010A84` | table `03FB92` + the harness beside it | Enderal_Occlusioned_Dungeons.esp |
| Bloodsworn | Castle Ad'Balor, Depths | `FortAdBalorL3 05A727` | flat ground 290 units east of the boss chest `05CE8E` (it stands on a 40-degree root-covered slope) | EGO |
| Powder Duelist | Powder Mines, Sulfur Stillhouse | `DesertPulverminenL4 0D24BD` | round the desk with the coin stack `0D2F0A`, the hat on it, the gloves on desk `0D2F09` | EGO |
| Starseer Ranger | Old Soltyris, Firmament | `DesertAltSoltyrisL2 06E4F1` | floor beside the loot chest `04601E` | Skyrim.esm |
| Grovewarden | Shimmering Grove | `ShimmeringCove 079F43` | camp table `07A1C6`, the robes beside it | EVGAT_Enderal.esp |
| Veilwalker | Shadow Echo Mine | `SchattenechominePart01 0B525D` | round the loot chest `0C03AD`, on its end table and the alchemy bench | EGO |
| Dust Pit Brawler | Undercity, Dust Pit | `UndercityBarracks3BashHole 076E70` | table `07A74B`, the tunic beside it | Dust Pit Revised.esp |
| Eclipse | Fogwatch, Laboratory | `PilzwaldDungeonBurgLabor 0EB818` | round and on the alchemy workbench `0EBB7D` | EGO |
| Starling Tinker | Agnod, Machine Rooms | `AgnodLevel01Engine 0A9EB9` | floor round the boss chest `0366CC` | EVGAT_Enderal.esp |
| Deathbinder (2026-11-29) | Gravespath, Depths | `DGraeberpfadeL2 0C566D` | floor round the large loot chest `13F377` | SporesWhisperwoodLeavesGoldenforst.esp (same as FS's but for its name's localisation) |
| Vanguard (2026-11-29) | Castle Dal'Galar, Smithy | `MQ11CaliaCastleSmith 0D9B6D` | on and round the armory gallery's long table `0DFF65` | Skyrim.esm |

**How it is generated** (`tools/places.py` = the picks; run `00-scan-cells.py`, then `02-place-sets.py`):

- `00-scan-cells.py` walks every enabled plugin (profile Ultra) for the ten cells: who overrides each CELL header
  (the last one is copied verbatim into our override) and which plugins add or move refs there (`cells.json`).
  Four list mods do: EVGAT (three cells), Enderal Occlusioned Dungeons (Old Borderwatch), Dust Pit Revised (842 refs:
  it rebuilds the Dust Pit) and EGO SE - Secure Chests (Dust Pit). They are serialized into `reference/mods/`
  (`EVGATEnderal`, `OccludedDungeons`, `DustPitRevised`, `EGOSecureChests`) and `02` reads them in load order; it
  stops if a cell gains a plugin it does not read. Refs disabled for good (Initially Disabled, enable parent the
  player, opposite: Dust Pit Revised's way of removing the base refs) are ignored.
- `02-place-sets.py` lays each set's pieces out, largest first, on the tables within 420 units of the anchor
  (Sting and Rise's `find_spot` rule: the whole box on the flat top, nothing rising in the band above it), then on
  the floor round the anchor: a height map of the ground (up to 60 units over the floor height, so a low cave
  ceiling is not ground), where a piece fits if the ground under its box is a plane sloping 18 degrees at most,
  with nothing rising more than 4 units above it within 4 units of the box, no piece already placed there, and the
  cell's navmesh within 12 units of it (a crate top is flat too). The piece is tilted onto that plane. Old Soltyris'
  Firmament has no navmesh: there the plane must lie within 12 units of the floor height.
- Ground models lie as their nifs have them, except the Powder Duelist's four hats, which stand upright (`POSE`,
  crown up, read from renders). The old Eclipse robe, hood and mantle had poses too; they went with the Eclipse Mage
  Outfit (2026-11-29).
- The Inquisitor's hats named the worn (skinned) hat as their male world model, so a dropped hat drew wrong for
  everyone but women: `01-build-sets.py` (`GROUND_MODEL_FIX`) gives both sexes the ground model `Inq_Hat_go.nif`.
- `02` writes a top-down render of each layout to `tools/layouts/` (ignored by git) and asserts each piece's mesh,
  read back from the record's placement, lies where the layout put it. Round trip of the built plugin: all 57
  refs and all ten headers identical.
- Rerun `00` then `02` when one of these cells changes in the load order (or a set's mod changes its ground models).

## The Starling Tinker's own look (2026-11-20)

Curator: "better textures / cubemaps" for the Gadgets set, then "remove the fur around the boots in favor of a metal
gold trim". The set is a kitbash of vanilla parts (Dwarven armor, sphere/steam/spider centurion, Spellbreaker,
Dawnguard, Ebony and glass plates; Thieves Guild, Dragonborn Dark Elf, Stormcloak and mage-apprentice leathers),
so its look was whatever those vanilla paths resolve to: Bethesda's compressed 2K diffuses with 256-512 env masks.
Those paths are shared with the real Dwarven armor and the centurions, so the set gets **its own textures**.

- **The look** was picked from renders of the set's real meshes (`tools/tinker_preview.py`: a small textured
  software renderer, studio reflection on env-mapped shapes; option sheet in `tools/layouts/tinker_looks.png`):
  the curator chose **Starling gold** over polished bronze, brass + gunmetal and gold + silver, matching Clockwork
  Thunder and the Starling Power Armor.
- **How:** `tools/03-build-tinker.py` writes the textures and the trim meshes into the MO2 mod (not committed) and
  `tools/tinker.json` (committed); `01-build-sets.py` (`apply_tinker`) turns that into 18 texture sets
  (`0xAD1–0xAE2`) swapped onto the shapes by **model alternate textures** on every world, first-person and ground
  model the set's records name (shape name + depth-first geometry index, `tinker.geometry`, checked against
  PyNifly's order), and the trim's armor addon `0xAD0`. **Homebrew Dwemer's meshes are not modified or shipped:**
  its author (Bottlesda) allows modified files with credit but asks to be contacted before forks or asset use.
- **Gold:** every env-mapped shape's texture set through Sunrise's gold recipe (StingAndRise `gold_set`'s
  constants: luminance onto `GOLD_RAMP`, the normal map's highlight mask raised, a Complex Material mask checked
  the way Bottled Shaders tests it, Sunrise's gold chrome cubemap `RiseGold_e` where Complex Material is off).
  Metal = the source's own env mask; the Dwemer metal sheet has none and is all metal. Glass lenses unchanged.
- **Leather and cloth:** the source diffuse at 0.7 (as in the chosen render); normal maps kept. **Black cloth**
  (curator, same day: "change the red colour hood / scarf and belt to a black"): the Dragonborn Dark Elf hood
  (`Dark_Elf_Outfit_male_hood_1`, both helms), its robe worn as the scarf (`Dark_Elf_Outfit_male_robe_1`) and the
  Stormcloak Solitude cuirass worn as the waist sash (`Anus2`) - each texture used by that shape alone in the set -
  have their red texels (weighted by redness) moved to charcoal `BLACK` by their own relative brightness, so the
  folds stay (`BLACK_CLOTH`); the sash is a 21% corner of the Stormcloak atlas.
- **Fur:** the boots' fur cuff is its own alpha-tested shape (`boots:1`): a 4x4 fully transparent diffuse hides it
  (worn and ground models).
- **Boot trim:** a gold band round each boot top with a rolled lip over the edge and a bead at its foot
  (`PROFILE`), built on the shaft (`boots:0`) of all four worn boots (male/female, weight 0/1, same topology:
  72 columns, ray-cast onto the shaft below its rim, so it follows the slanted rim), skinned with the shaft's own
  bone weights (the calves), Sunrise's plain ornament gold set. It also covers the fur painted into the shaft's
  top. Worn as a second addon of the boots; the **ground boots have no trim** (that would mean shipping a modified
  copy of the mod's ground mesh).
- **Sources:** the game's archives, or Pretty Enderal Armory where it wins (credit Caenraes); never another loose
  retexture (`tinker.LOOSE_OK`). Depends on Patch Collection for Sunrise's `RiseGold_e` and `RiseOrnament_*`.
- **PG Patcher:** `*\zenderal\prophecysets\*` and `*\hbr\*` are in its blocklist (2026-11-20), so a rerun
  cannot rewrite the trim or the shaders the swaps rely on.
- Rerun `03` then `01` after Homebrew Dwemer, Pretty Enderal Armory or Sunrise's gold changes. Before/after render:
  `tools/layouts/tinker_built.png`. Unverified in game.

## 2026-11-29: re-sourced sets, Necromancy and the Vanguard

The curator, one after another: "Change Sorcery to these" (Desert Trader, with the mod's picture), "change Druid to"
Flora Druid, "install this one for Necromancy" / "Necromancy should be this version of Ebonwraith" (its picture: the
robes with the spiked crown), "Change the Rage Heavy set to this" (Wild Boar Hunter) and "have the Gorm armor be a light
armor variant", then "Make another unique set for the Fluted armor not related to rage but stamina / damage
focused". Set names and bonuses of the three re-sourced sets are unchanged; the new piece names, the Deathbinder and
the Vanguard (names and bonuses) are ours, open to the curator's renaming. What the generator gained:

- **`MIX(men's record, women's record)`:** a piece whose addons take the men's models from one of the mod's records
  and the women's from another. The Eclipse uses it to reproduce the mod's picture, whose two palettes are mixed: men
  the dark star-pattern scarf, the light top (blue vest, white shirt) and dark trousers / gloves / boots; women the dark
  corset top under the light mantle and light trousers / gloves / heels, and the light scarf (the picture shows no
  women's scarf; the dark one is royal blue).
- **Pieces from a second mod** (`'Gorm/<EditorID>'`) and **a piece's own armor type and material** (`LIGHT_VARIANT`,
  4th element): the Bloodsworn's Gorm pieces are light alternatives in every slot and count toward the same set.
- **A set outside the trees** (`tree None`): its counter is its own global, `ZPS_Vanguard_SetCount 0xBB8`
  (`OWN_COUNTER`, base + 0x38), and all three tiers live in this plugin.
- **The Deathbinder's belt** (`tools/04-build-belt.py`, then `01`): Ebonwraith 2.0 points every belt at the paid
  Creation Club Daedric Mail (`textures\CreationClub\BGSSSE050\...\DaedricTorso_*`), which Enderal lacks (the free
  Saints & Seducers textures it also uses ship with the list's AE content, `ccBGSSSE025-AdvDSGS.bsa`). Vanilla's
  `daedricarmor.dds` does not match the belt's UVs, so `04` paints its own 1024 texture over the belt's 12 UV islands:
  brown leather with darkened edges and a stitch row, the buckle frame and the strap's tip brushed silver (islands
  3 and 7, picked from a 3D render of the islands), with normal (specular in alpha) and env mask; texture set `0xAF0`
  swapped onto `belt_2` by model alternate textures on the robes' worn models (men index 4, women 3: **the SMP
  patch's meshes**, which order their shapes differently from the main mod's) and ground model (index 2). Textures in
  the sets' MO2 mod (`textures\Zenderal\ProphecySets\Deathbinder\`), not committed; `belt.json` committed.
- **Necromancy's tier III** is in Prophecy's `ZP_WillingSacrificeEffect` (recompiled, deployed to Patch Collection;
  backup `E:/Zenderal-backups/2026-11-29-prophecy-sets-swap/`).
- Renders used to choose and check (`tinker_preview`'s renderer on the mods' worn meshes) were scratch files.
- **3BA genital shapes:** Desert Trader's women's top carries 3BA's `3BA_Vagina` / `3BA_Anus` shapes on
  `femalebody_etc_v2_1.dds`, which no mod in the list provides; they sit under the trousers (an uncounted extra).

## Open

- Ticking the MO2 mod, a Wabbajack Include rule (or folding it into Patch Collection), and the in-game test.
- Permissions: **curator's decision (2026-11-29): "We still should require the original mods so perms should not
  matter."** The list installs every source mod from Nexus through Wabbajack, and this plugin only names their mesh
  and texture paths; none of their files are copied, modified or shipped (the belt and Starling Tinker textures are
  our own). Credit each author in the list's credits. For the record, the pages read: Desert Trader (SmolSaltLemon)
  and Ebonwraith (LeiteUHT) allow asset use with credit; Flora Druid, Wild Boar Hunter Armor and Master Thief Armor
  (FafnyB) ask to be asked before asset use; Homebrew Dwemer (Bottlesda) before forks.
- Desert Trader Vanilla Refit: installed and enabled in Ultra 2026-11-29 (directly below Desert Trader in MO2;
  profile backup `E:/Zenderal-backups/2026-11-29-desert-trader-refit/`); the in-game look of the Sorcery set on a
  man is untested. The co-op profile gets it when it is rebuilt from Ultra.
