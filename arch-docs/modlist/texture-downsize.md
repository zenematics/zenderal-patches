# Textures worth downsizing

## Smaller versions the authors already offer

Checked on the Nexus file pages, 2027-01-02 (52 heaviest texture mods; 7902 and 65274 are hidden without a login). "Now" is what wins in Ultra on disk; "after" scales it
by resolution (a half-size texture is a quarter of the bytes), except Mari's flora and Embers XD, which use the download-size ratio.


**Swapped in the live list 2027-01-02 (not seen in game yet):** the four `ETATU nor` packs to 2x, CM Textures ALL to 2x, Akropolis Stones
to 4K, Mari's flora to Medium, Myrad to half size, Vanilla Table Replacers to **1K** (not 2k 1k). On disk 35.6 GB to 10.3 GB; each
new pack holds every file the old one did. The ETATU mods and Akropolis were renamed (2x, 4K) in every profile's `modlist.txt` and
in PG Patcher's `modrules.json`, which keys its priorities by mod name. `ETATU - CM Textures ALL 2x Hotfix 0.92c` is installed
**unticked**: 115 of its 122 files are meshes, 77 of its files are new to the list, and the 4x setup never had it.
Old mods, archives and configs: `E:/Zenderal-backups/2027-01-02-texture-swap/`.

Mari's flora installer picks (recovered by CRC): Black Deathbell with vanilla foliage, new-meshes Juniper, blue Glowing Mushrooms for ENB,
green Jazbay, burgundy Nightshade, green Ivy, dark Spiky Grass, red Scathecraw, dead Canisroot.

**An archive no mod names can still be in use:** a compile matches files by content. Skyrim Flora Overhaul 2.74a, TomatoRim's UPDATE,
MO2's own archive, xLODGen Output Terrain 2, ENDERAL Creature Asset Pack, Improved Camera First Person Animations, Bladestaff of Skyrim,
DA Staff Stances 1.5, Modern Stagger Lock and MaxsuBlockOverhaul all look unused in MO2 and are not. Compare by CRC before deleting.


| Mod (Nexus id) | We use | Smaller version | GB now | GB after | Verdict |
|---|---|---|---|---|---|
| Enderal - This And That Upscaled (663) | `ETATU nor` architecture, misc, statue, landscape **4x** | the same four packs at **2x** | 16.6 | ~4.1 | **Swap first.** Upscaled normal maps, many larger than their colour map |
| ETATU - Complex Material Addon (811) | CM Textures ALL **4x** | CM Textures ALL **2x** + its 2x Hotfix 0.92c | 6.5 | ~1.6 | **Swap**, compare in game |
| Mari's flora (45952) | **High** | **Medium** (Low also exists) | 1.5 | ~0.5 | **Swap**: small plants |
| Akropolis Stones (393) | **8K** | **4K** | 1.2 | ~0.3 | **Swap** |
| Vanilla Table Replacers (33041) | **4k 2k** | **2k 1k** | 0.55 | ~0.14 | **Swap** |
| Myrad Texture Upscaled (614) | 16K | **half** or quarter the size | 0.54 | ~0.14 | **Swap** to half (8K) |
| Embers XD (37085) | full | **2K**, 1K | 0.43 | ~0.25 | Minor |
| Vanaheimr Mountains (115471) | 4k | 2k | 0.20 | ~0.07 | Keep: large on screen |
| SRP Enderal (407), all four parts | 2K | 1K | 9.8 | ~2.4 | Lower options only: covers most of the world |
| ETATU Plants and Bark (655) | 2x | none smaller | 2.2 | | Already the smallest |
| TomatoRim PBR Landscapes (177621) | 1K | none smaller | 1.1 | | Already the smallest |
| Stony AF Markarth (68815), Nordic Northern Roads (79468), Desert Trader (182118), Grievous Rose (149519), SkFO (93712) | 2K | none smaller | 2.2 | | Already the smallest |

The six swaps: about **26.9 GB to 6.8 GB**.

**Heavy, but no smaller version on the file page:** Pretty Enderal Armory (1072, 9.6 GB, mostly 2K already), Book Covers of Enderal 4K
(733, 4.4), Skyrim 202X Architecture and Other (2347, 4.7), Sassy hair (160675, 2.4; its 1K files are for vanilla hair only),
Skyrim 3D Furniture (23552, 1.4), Ordo Legionis muskets (56007, 1.2, uncompressed), Glorious Doors (32376, 1.1),
Mihail's goblins (24525, 0.9). These would need our own resize, the list below.

## What we could resize ourselves

Scanned 2027-01-02: every loose `.dds` that wins in the Ultra profile (30,196 files, 103.8 GB). **1077 files could shrink from 26.3 GB to 6.0 GB.**
Every file is in [`texture-downsize.csv`](texture-downsize.csv), biggest saving first. Nothing has been changed.

Sizes are on disk. In game only what is near the player is loaded, so this is not the video memory saved. BSA textures were not scanned.

### Rules used

- Small things (clutter, books, weapons, plants, furniture, effects, guns): 2K at most. Everything else: 4K at most.
- A normal or mask map above 2K is never larger than its own colour map.
- Uncompressed textures: BC7 with mipmaps.
- Left out: sky, interface, terrain, LOD, generated LOD output, facegen, tint masks, fur shells, and savings under 1 MB.
- Folder names decide "small", so check a file before shrinking it: some plants and furniture are large on screen.

### By mod

| Mod | Files | GB now | GB after | Main change | Why |
|---|---|---|---|---|---|
| ETATU nor architecture 4x | 116 | 6.11 | 1.47 | 8K→4K (59), 4K→2K (53) | over 4K |
| ETATU nor misc 4x | 112 | 3.01 | 0.65 | 4K→2K (82), 8K→4K (21) | small prop |
| Book Covers of Enderal 4K | 259 | 2.72 | 0.68 | 4K→2K (259) | small prop |
| ETATU nor statue 4x | 23 | 1.88 | 0.47 | 8K→4K (23) | over 4K |
| -Skyrim 202X 10.0.1 - Other PART 3 | 65 | 1.26 | 0.21 | 4K→2K (46), 8K→2K (8) | small prop |
| Mari's flora | 68 | 1.26 | 0.27 | 4K→2K (62), 8K→2K (6) | small prop |
| -Skyrim 202X 10.0.1 - Architecture PART 1 | 26 | 1.26 | 0.31 | 8K→4K (18), 4K→2K (4) | over 4K |
| Ordo Legionilis (Imperial Muskets) | 40 | 1.13 | 0.21 | 4K→2K (36), 2K→2K (4) | small prop, uncompressed |
| Akropolis Stones 8K HD Retexture | 14 | 1.17 | 0.29 | 8K→4K (14) | over 4K |
| ETATU - CM Textures ALL 4x | 58 | 1.12 | 0.26 | 4K→2K (55), 8K→4K (2) | bigger than its 2K colour map |
| Zenderal - Ordo Legionis Compressed Textures | 38 | 0.79 | 0.20 | 4K→2K (38) | small prop |
| Skyrim 202X Complex Terrain Parallax | 6 | 0.56 | 0.05 | 16K→4K (3), 2K→2K (3) | over 4K |
| Myrad Texture Upscaled | 3 | 0.50 | 0.06 | 8K→4K (2), 16K→4K (1) | over 4K |
| Blended Roads Retexture BETA | 5 | 0.42 | 0.09 | 8K→4K (4), 8K→2K (1) | over 4K |
| TomatoRim PBR - Landscapes | 7 | 0.31 | 0.05 | 4K→2K (5), 8K→4K (1) | bigger than its 2K colour map |
| Pretty Enderal Armory | 40 | 0.28 | 0.07 | 4K→2K (17), 8K→4K (13) | small prop |
| ETATU nor landscape 4x | 9 | 0.19 | 0.05 | 4K→2K (9) | bigger than its 2K colour map |
| Fluted Armor SE | 3 | 0.17 | 0.04 | 8K→4K (3) | over 4K |
| A Gentleman's Flintlock Armoury - Special Edition | 20 | 0.18 | 0.06 | 4K→2K (8), 1K→1K (7) | uncompressed |
| SRP Enderal - Ruins and Misc (2K) | 23 | 0.16 | 0.04 | 4K→2K (23) | small prop |
| Hands of the Prophet - Jespar Only | 11 | 0.15 | 0.04 | 1K→1K (5), 2K→2K (4) | uncompressed |
| Stockade Wood Revamped Texture 4k - 2k | 3 | 0.13 | 0.02 | 2K→2K (2), 4K→2K (1) | uncompressed |
| Hogwarts in Skyrim | 9 | 0.13 | 0.03 | 1K→1K (5), 2K→2K (3) | uncompressed |
| Skyrim 3D Furniture | 6 | 0.09 | 0.02 | 4K→2K (6) | small prop |
| Hvergelmir's Aesthetics - Beards | 4 | 0.08 | 0.02 | 4K→2K (4) | bigger than its 2K colour map |
| 4K textures for the ruins chests urns and a wood | 5 | 0.07 | 0.02 | 4K→2K (5) | small prop |
| Eclipse Mage Outfit | 5 | 0.07 | 0.02 | 4K→2K (5) | small prop |
| DrJacopo's - 3D Sword Ferns (Low Poly Nexus Version) | 3 | 0.06 | 0.02 | 4K→2K (3) | small prop |
| Static Mesh improvement Mod - SMIM - Quality Addon | 3 | 0.06 | 0.02 | 4K→2K (3) | small prop |
| Enderal Remastered Armory Part 1 - Standard Armory | 8 | 0.05 | 0.01 | 8K→2K (4), 4K→2K (2) | small prop |
| Pocky's 4k human female makeup | 1 | 0.06 | 0.02 | 4K→4K (1) | uncompressed |
| High Poly Project | 4 | 0.05 | 0.01 | 4K→2K (4) | small prop |
| KataPUMB Magic Package | 6 | 0.04 | 0.01 | 1K→1K (5), 2K→2K (1) | uncompressed |
| Enderal Dead Adventurer Gear SE | 3 | 0.04 | 0.01 | 4K→2K (3) | small prop |
| SRP Enderal - Architecture (2K) | 2 | 0.04 | 0.01 | 8K→4K (2) | over 4K |
| Enderal NPC Overhaul | 3 | 0.05 | 0.02 | 2K→2K (3) | uncompressed |
| SFO Complex Grass ENB | 1 | 0.04 | 0.01 | 8K→4K (1) | over 4K |
| Dint Hair Pack 02 | 2 | 0.04 | 0.01 | 2K→2K (2) | uncompressed |
| Malphas' Blessing | 10 | 0.04 | 0.01 | 1K→1K (10) | uncompressed |
| Embers XD | 2 | 0.03 | 0.01 | 4K→2K (1), 8K→4K (1) | small prop |
| CC's HQ Barset | 2 | 0.03 | 0.01 | 4K→2K (2) | small prop |
| Pretty Righteous Path Armory | 4 | 0.03 | 0.01 | 8K→4K (3), 1K→1K (1) | over 4K |
| EBONWRAITH - Dark Knight Armors and Weapons | 2 | 0.03 | 0.01 | 4K→2K (2) | bigger than its 2K colour map |
| DAR Rifles Standalone | 2 | 0.03 | 0.01 | 2K→2K (2) | uncompressed |
| Zenderal - Patch Collection | 4 | 0.03 | 0.01 | 8K→4K (3), 2K→2K (1) | over 4K |
| Awesome HD Barrels | 2 | 0.03 | 0.01 | 4K→2K (2) | small prop |
| Lifesworn Vestiges | 3 | 0.02 | 0.01 | 4K→2K (3) | small prop |
| Water for ENB - Particle Waterfalls | 2 | 0.02 | 0.01 | 4K→2K (2) | small prop |
| Dwemer Automatons Glowmapped | 2 | 0.02 | 0.01 | 4K→2K (2) | bigger than its 2K colour map |
| Iron Golem -Mihail Monsters and Animals (SE-AE) | 1 | 0.02 | 0.01 | 4K→2K (1) | small prop |
| Black Stone Necklace Replacer - Amulet of Articulation Replacer | 1 | 0.02 | 0.01 | 2K→2K (1) | uncompressed |
| Tempered Skins for Males - Dressed Version | 1 | 0.02 | 0.01 | 2K→2K (1) | uncompressed |
| dwarven colossus (SE-AE) v 1.3 | 1 | 0.02 | 0.01 | 2K→2K (1) | uncompressed |
| Stunning Statues of Skyrim | 3 | 0.02 | 0.00 | 1K→1K (3) | uncompressed |
| Static Mesh Improvement Mod | 2 | 0.02 | 0.00 | 4K→2K (2) | small prop |
| SPR PBR - Architecture Dungeons Misc | 2 | 0.01 | 0.00 | 4K→2K (2) | small prop |
| TB's Improved Smoke | 1 | 0.02 | 0.01 | 4K→2K (1) | small prop |
| Wendigo Creature Mod Enderal SE(Vatyrs Replacer) | 1 | 0.02 | 0.01 | 4K→2K (1) | bigger than its 2K colour map |
| Burnt Wood (Glow) | 1 | 0.02 | 0.01 | 2K→2K (1) | uncompressed |
| R's Windmill | 1 | 0.02 | 0.01 | 2K→2K (1) | uncompressed |
| Bottled Shaders | 1 | 0.01 | 0.00 | 0K→0K (1) | uncompressed |
| Dynamic Impact - Slash Effects X | 3 | 0.01 | 0.00 | 1K→1K (3) | uncompressed |
| Sowables of Skyrim - Leeks | 1 | 0.01 | 0.00 | 4K→2K (1) | small prop |
| SRW0 Voltage | 2 | 0.01 | 0.00 | 4K→2K (2) | small prop |
| Castle Bleakstar - Neo Enderal | 1 | 0.01 | 0.00 | 1K→1K (1) | uncompressed |
| Ducks and Swans 2 | 1 | 0.01 | 0.00 | 1K→1K (1) | uncompressed |
| Expressive Facegen Morphs SE | 1 | 0.01 | 0.00 | 1K→1K (1) | uncompressed |
| Icy Cave Remaster | 1 | 0.01 | 0.00 | 1K→1K (1) | uncompressed |
| Ships of the First Vassals | 1 | 0.01 | 0.00 | 1K→1K (1) | uncompressed |
| The Duneville Supply Ship - Neo Enderal | 1 | 0.01 | 0.00 | 1K→1K (1) | uncompressed |
