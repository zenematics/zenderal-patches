# Necromancers → `Zenderal - Necromancers.esp`

- **Status:** built 2026-11-29; casters re-dressed the same day (the Deathbinder swap, below). The plugin reads back
  as built (Spriggit round trip keeps all 139 records and all 871 placed refs), and every FormKey resolves to its
  five masters or itself. xEdit not run. **Unverified in game.**
- **Shape:** patch, ESL, HEDR 1.7. Records `0x800–0x9FF` (gear: addons `0x800–0x814`, armor `0x820–0x834`, weapons
  `0x840–0x84A`, first-person statics `0x850–0x85A`; faction `0x860`, weapon lists and outfits `0x861–0x870`, belt
  texture sets `0x8F0–0x8F3`, NPCs `0x900–0x935`); placed refs `0xA00–0xD66` (190 actors, 681 props in 31 camps,
  36 Vyn cells). Overrides: only the Vyn WRLD header and those 36 cell headers, each copied verbatim from its winner.
- **Masters:** Skyrim.esm, Update.esm, Enderal - Forgotten Stories.esm, `Enderal SE - Gameplay Overhaul.esp`
  (donor perks, items, spells), `KataPUMB_SpellPackage.esp` (its Lost One summons).
- **Load order:** right before `PG_1.esp` / `DynDOLOD.esp` (after every Vyn cell editor: the cell headers it
  forwards are the last overriders' as of 2026-11-29). **Rerun 02 → 03 whenever a plugin that edits a Vyn cell
  changes.**
- **Ships in:** its own MO2 mod `Zenderal - Necromancers` (plugin + the four belt textures), ticked in Ultra
  2026-11-29 (profile backup `E:/Zenderal-backups/2026-11-29-necromancers-tick/`). Before the next compile it needs a
  Wabbajack Include rule or a move into Patch Collection.
- **Needs:**
  - EBONWRAITH - Dark Knight Armors and Weapons 2.0 (Nexus 172689, crafting-only file) and its EBONWRAITH - HDT SMP
    Patch, installed with the plugin `LEITEUHTDarkKnight.esp` **unticked** (meshes and textures only), the SMP patch
    above the main mod in MO2 (the belt swaps name the SMP meshes' shape indices).
  - **Eclipse Mage Outfit HDT-SMP** (Nexus 77244), its plugin `Eclipse Mage Outfit.esp` **unticked**. Re-enabled in
    Ultra 2026-11-29 for the casters (Prophecy Armor Sets had dropped it that morning) and moved **below Pretty Enderal
    Armory** in MO2 (profile backup `E:/Zenderal-backups/2026-11-29-necromancers-eclipse/`). Pretty ships its own
    copies of six of Eclipse's textures (`Upper/Lower` normal, mask, glow; `Boots` normal and mask) and of its two SMP
    XMLs, because Enderal's Fine Robes (`ClothesJarl 05DB7B`, worn by Samuel Goldfurt and found in noble wardrobes)
    wear the Eclipse robe mesh under Pretty. With Eclipse ranked above it, as it was from 2026-11-19, Eclipse's
    originals replaced Pretty's on those robes.
  - Kata's spell package (already in the list).
- **Credit:**
  - **LeiteUHT** (Ebonwraith; asset use allowed with credit), and the authors it credits: Xavbio (textures),
    Furexarot (physics XMLs and rigs), NordwarUA (shield), Jg1 and Raymondgcx1 (weapon meshes). Their page asks to be
    told when the mod goes into a project, and to be asked before their files are modified with generative AI. We do
    not modify them: the meshes are referenced unchanged and the records are ours. **Message LeiteUHT before
    shipping.**
  - **nukanekom3260** (Eclipse Mage Outfit). Their page asks for permission before anyone uses its assets, and to be
    asked before their files are modified with generative AI. We neither copy nor modify them: the mod is required, its
    meshes are referenced unchanged, nothing is redistributed. That is the curator's stance for Prophecy Armor Sets'
    source mods. A courtesy message is still worth sending.

## The request

Curator, 2026-11-29: a new enemy faction of necromancers, from death knights in full armor to necromancers in robes
summoning undead, wearing the Ebonwraith armor, allied with the undead. Picked in the design questions: overworld
camps; a renegade Phasmalist cult; loot wearable and rebalanced onto EGO's ladder; tiers across the whole game.

The cult's name, **the Ebon Covenant**, and every in-game name are working names (`roster.py` `CULT` and the role
names; `gear.py` for the gear).

## What Enderal already had

- **No living necromancer enemies in the world.** The only Phasmalist NPCs are Forgotten Stories' 21 ghost
  "Apparitions" (`_00E_FS_Phasmalist_Faction 01F272`, Ally to the player: the player's own summons).
- **The necromancer archetype exists**: the Entropy Mages / Entropists (`_12E_Hexe0*`, `_19E_UniEntropieschuelerin`,
  `_28E/_33E_UniEntropiemagier`): class `CombatMageNecro 0C969F` or `CombatMageConjurer 01CE14`, combat style
  `csWarlock 044CD0`, Conjure Skeleton, Chaos Nova, Reanimate. They are the casters' donors.
- **No leveled NPCs.** Enderal has no LVLN records: every enemy has a fixed level (its EditorID's `_NNE_`) and the map
  is banded by region. So "tiers across the whole game" is done Enderal's way: a camp takes the tier of the level of
  the enemies around it.

## The faction

`ZNC_CovenantFaction 0x860` is BanditFaction's relations (FS's winning record) with BanditFriendFaction dropped and
**Ally to UndeadFaction `005104`** added. Every member is **also in UndeadFaction**, which is Ally to itself (FS
owns it; nothing in the list overrides it). So the undead treat them as their own without any override, the members
inherit UndeadFaction's Enemy to the player and the town factions, and stay Neutral to bandits. That is how Enderal
makes its four bandit-friendly undead (`BanditFriendFaction 02F431`). Nothing in Enderal 2.1, EGO or our patches
reads UndeadFaction membership (grep 2026-11-29: only NPC and faction records name `005104`), so no anti-undead
effect hits the human members. Summoned and reanimated creatures are their caster's allies anyway (commanded actors).

## The roster (`tools/roster.py`)

Each record is a copy of an Enderal enemy of the same archetype and level **as it wins in the load order** (EGO for
all of them): its level, stats, skills, class, perks (EGO's `XionNPCHumanoid`), keywords, death item
(`_00E_FS_DeathItem_Human`), loot lists and `_00E_EPOnDeath` reward. What changes: name, factions, outfit, spells,
AI (Aggressive, Brave, Helps allies), the camp package and the face. Dropped from the donor: its weapon lists (the
outfit carries the weapon), its face data, `ActorTypeBoss` (the Entropist donors are named bosses; only the Ebon Lord
keeps it), its compression flag, and region-specific loot (Arp/Sunborn lists on the Sunborn donors).

**Faces** come from a Traits template: 17 generic Enderal bandits and mages, five races and both sexes (race, sex,
face, its facegen, voice, height, weight). Each (role, tier) has 4 records (the Lord 2), cycling the faces.

| Role | Tiers (donor, level) | Gear | Spells |
|---|---|---|---|
| Covenant Acolyte | I `_12E_Hexe04` 12, II `_12E_Hexe01` 12 | Ebonwraith Tunic and Hood; Eclipse Gloves and Boots | Conjure Skeleton, Death Spark, Drain Life, Ward |
| Covenant Necromancer | II `_19E_UniEntropieschuelerin` 19, III `_28E_UniEntropiemagier` 33 | Eclipse Robes, Hood, Gloves, Boots; DK dagger | Kata's Lost One Warrior (II) / Mage (III), Reanimate, Death Spark, Drain Life / Chaos Nova, Ward, Mage Armor (III) |
| Covenant Soulbinder | III `_33E_UniEntropiemagier` 33, IV `_45E_Sunborn01Mage` 40 | Eclipse Robes, Cloak, Gloves, Boots + Pauldron, Vambraces, Greaves (cosmetic); DK dagger | Lost One Knight (III) / Lich (IV), Reanimate / Revenant, Deaththunder / Deathstorm + Death Spark, Ward, Mage Armor (IV) |
| Death Knight Squire | I `_10E_Bandit04` 10, II `_20E_BanditDUPLICATE002` 20 | Mail, Helmet, Greaves; EGO steel 1H + steel shield or 2H | — |
| Death Knight | II `_20E_Bandit06Heavy` 20, III `_30E_BanditDessert01` 30, IV `_45E_Sunborn03` 40 | Half Plate, Horned Greathelm or Helmet, Gauntlets, Greaves; DK 1H + shield or 2H | Winter Skin (III, IV) |
| Death Knight Champion | III `_30E_BanditDessert03` 30, IV `_45E_Sunborn02` 40 | Plate Armor, Horned Greathelm, Gauntlets, Sabatons; DK 1H + shield or 2H | Winter Skin, Conjure Skeleton |
| Ebon Lord | IV `_45E_Sunborn04`, raised to level 50, Health offset × 1.6, EP 400 | Plate Armor, Crowned Helmet, Gauntlets, Sabatons, DK 2H; carries the Crown of the Ebon Lord | Winter Skin (50), Lost One Knight, Reanimate; `ActorTypeBoss` |

Spell values are their winning ones (`arch-docs/magic`). Kata's summons have no conditions; EGO's Conjure Skeleton
tops out at a level-10 skeleton, hence Kata's ladder above tier I. Every caster gets `csWarlock`.

**The raised dead** placed in each camp (1–3) are Enderal's own undead at the tier's level, on vanilla/UCR races:
I `_08E_LostOne`, `_14E_LostOne`; II `_16E_LostOneBlackVer1`, `_20E_Skelett_Range1500`, `_20E_LostOne01Bow`;
III `_25E_Skelett02/03`, `_26E_LostOne01`; IV `_38E_LostOneLord01_Aggressive`, `_30E_LostOneDesert05`,
`_25E_Skelett03`. **Never a skeleton on Mihail's race** (Enemy Density's crash postmortems): `01` refuses one, and
did: `_40E_SkelettGhost_Range1200` wins on that race in the full load order (Lost Ones Revised).

## The gear (`tools/gear.py`, `build_gear.py`)

21 armor pieces and 11 weapons as our own records (`ZNC_*`) on two mods' meshes (`gear.MODS`):

- **Ebonwraith:** the knights' Mail / Half Plate / Plate Armor, Winged Helmet, Horned Greathelm, Crowned Helmet (the
  Lord's), Gauntlets, Greaves, Sabatons, Shield and 11 weapons; the acolytes' Tunic and plain Hood; the Lord's crown.
- **Eclipse Mage Outfit:** the necromancers' and soulbinders' Robes, Hood, Cloak (a hooded cloak, the soulbinders'
  head piece), Gloves and Boots (every caster's), and the soulbinders' shoulder, arm and leg plates (biped slots
  57/59/60).

Each piece sits at one EGO tier (EGO's winning ladder, ArmorBalance's scan): heavy cuirass Mail 39.1 (Fine Steel) /
Half Plate 44.7 (Starling) / Plate Armor 52.8 (Endralean Plate); light Tunic 23.9 and Hood 13.1 (Thief), Robes 27.0,
Hood and Cloak 17.1 (Assassin), Gloves 10.1 and Boots 9.3 (between the two); heavy helmets 20.1–28.8, gauntlets
18, greaves 12.6, sabatons 21.6, shield 43.6. The three plates are cosmetic: clothing with no armor, Prophecy Armor
Sets' `EXTRA_STATS` shape. Weapons are at Starling's values (sword 18, mace 22, greatsword 31, warhammer 36), with
Starling's speed/reach/stagger. Ebonwraith's own numbers were Skyrim's (its robes, 38, beat every light cuirass in the
list); Eclipse's are clothing with no armor. Keywords are Enderal's (`ArmorLight`/`ArmorHeavy`, slot, material,
`VendorItemArmor`; `WeapTypeMelee`, which EGO's perks read). Lootable from corpses; not craftable or temperable (no
recipes).

**Kept apart from the Deathbinder** (curator 2026-11-29: "keep our Prophecy set unique"). Prophecy Armor Sets'
Necromancy set is Ebonwraith's Robes, Gloves, light Boots, Crowned Hood and Mask (`crownedhelmethooded`). None of them
is in `gear.py`. Nor is Ebonwraith's Hooded Helmet (`hoodedcrownedhelmet`): renders show it is that same crowned
hood worn over a helmet. The first build had dressed the necromancers in those robes, gloves and boots, the
soulbinders in the crowned hood and the Lord in the mask, so the set's look would have been common loot.
The casters moved to the Eclipse Mage Outfit (free since the Sorcery set moved to Desert Trader that morning; under
Pretty only one Enderal NPC wears its robe). The Lord moved to the Crowned Helmet, a plate helmet under the same
spiked crown, worn by him alone; the champions moved to the Horned Greathelm. The Covenant and the Deathbinder share
no mesh (checked against every model path of both plugins).

**Belts.** Ebonwraith 2.0 points every belt at a paid Creation Club texture Enderal lacks (BGSSSE050 Daedric Mail,
purple in game); its other Creation Club textures (BGSSSE025) ship with the list. `tools/04-build-belts.py` paints one
texture per Ebonwraith body piece the Covenant wears (Tunic, Mail, Half Plate, Plate Armor) over that piece's belt UV
islands with Prophecy Armor Sets' belt painter (each piece's belt has its own UV set). They are leather all over
(no metal islands picked yet). Swapped in by model alternate textures on the worn models and the ground model, **both
sexes**. The Eclipse pieces need none.

## The camps (`tools/02-plan-camps.py`, `03-build-camps.py`)

Planned with Zenderal - Goblins' reader and clearance rules (imported), on Enderal 2.1's masters plus every enabled
plugin up to `PG_1.esp`:

- **Site:** a flat walkable navmesh triangle outside Ark, the star city, the intro/temple regions, the tropical idyll
  and the Isle of Kor (deserts, Fogville and the Crystal Forest are open); 9000 units between camps; Enemy Density's
  quest clearance (3000 from quest/trigger/scene refs and persistent NPCs); 3500 from any Goblins pack or Enemy
  Density group; 1500 from any creature; Goblins' road, water, waterfall, people, farm-animal and settlement-marker
  clearances.
- **Tier:** the median level of the hostile NPCs within 9000 (`_NNE_` EditorIDs, at least 4): below 13 → I, 25 → II,
  38 → III, else IV; **no camp below local level 6** (the start area: tier I's casters are level 12). Placed scarcest
  tier first (IV, II, I, III). Targets 8 / 10 / 9 / 7; placed **8 / 10 / 9 / 4**: the high mountains rarely have the
  flat patch a camp needs.
- **Layout** (`roster.PROPS`, from Enderal's own camps: "Bandit Camp" cell -36,-6 and the Wild Mage Camp): a ritual
  ring `_00E_Beacon_SphereCircle_Ruined 14F4AE` with six floor candles, an open coffin, bones and a candle light;
  a burnt crucified corpse behind it; 360 units on, a campfire (`Campfire01LandBurning`, scale 0.78, with
  `LightCampFire01` 115 above, as Enderal's bandit camp), two sit markers, three ground bedrolls, firewood and the
  tier's lootable chest (`0?E_ChestSmall02Beute01*`). The whole layout turns to a random heading (12 tried); the
  ring shrinks (× 0.75, × 0.55) before it is dropped; every prop stands on walkable navmesh; flat props (ring,
  coffin, bedrolls, chest, firewood, bones) lie on the ground's fitted plane up to 15° (ProphecySets' verified
  rotation convention), the rest stay upright within a height tolerance. 25 camps got the full ring.
- **Members** stand round the ring (300 units, raised dead 220), facing it, on Enderal's camp package
  `_DefaultSandboxEditorLocation512 01B217` (it is what sits bandits at the fire and sleeps them in the bedrolls).
  Plain temporary refs: they come back with the engine's cell reset, like Enderal's own.
- **Refs** go into the cell their position is in; each touched cell's header (and its group files) and the WRLD
  header are forwarded from the last overrider, exactly as Goblins / Enemy Density do.

Camps on 2026-11-29: Borek's Farm (2), Cliff Camp, Dragon Aerie, Lighthouse of the Western Cliff, Myrad Tower
(Farmers Coast), Sawmill, Thur (I); Collapsed Path, Firerock (2), Honeybrewery, Icecrack, Lighthouse of Firerock,
Shipwreck, Smuggler's Harbor, Vatyr Encampment (2) (II); Agnod, Bone Farm, Crossroads, Fortress Rockwatch (2),
Moonglow Meadow, Old Silver Fortress, Stonepath, Western Cannon-Wall (III); Excavation Site (2), Old Iniath,
Shipwreck (IV). `tools/camps.json` lists each with its nearest map marker.

## Build

```
python -I src/UnresolvedRefsCleanup/tools/00a-serialize-all.py <all dir>     # or a fresh dump of Ultra
python src/Necromancers/tools/04-build-belts.py              # belt textures -> the MO2 mod; belts.json
python -I src/Necromancers/tools/01-build-records.py <all dir>
python src/Necromancers/tools/02-plan-camps.py <all dir> [<cache.pickle>]     # numpy: no -I
python -I src/Necromancers/tools/03-build-camps.py <all dir>
spriggit deserialize src/Necromancers/NecromancersESP -> Zenderal - Necromancers.esp
```

A rerun keeps every surviving camp's ref FormIDs (`camps.json` carries them). The 2026-11-29 dump skipped only
DynDOLOD.esp, Occlusion.esp and Vyn Full Extend (they load after this plugin).

## Open

- Belt metal islands for the tunic, mail and both plates (leather all over now): pick them from a render.
- In game: the Eclipse robe's and cloak's SMP cloth (Pretty's XMLs win), and the soulbinders' plates over the
  gloves and boots.
- Tier IV: 4 camps of 7.
- In game: faces (Traits facegen), summons and reanimation, members sitting/sleeping, props on slopes, the belts,
  allied undead, difficulty per tier, Papyrus load.

## Side finding (2026-11-29, not fixed here)

- **Zenderal - Goblins and Enemy Density forward Enderal 2.0 cell headers.** Their tools read
  `reference/base/` (2.0.12.4) as the base for cells no mod overrides: 16 of Goblins' and 76 of Enemy Density's Vyn
  cell headers equal 2.0's and drop what 2.1 added (OcclusionData, MaxHeightData, cell flags; a Location in 8 cells).
  Fix: point both readers at `reference/base-2.1.4.4`, rerun them.
