# ProphecySets → `Zenderal - Prophecy Armor Sets.esp`

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Prophecy Armor Sets.esp` + `ZPS_BannerRallyEffect.pex` + `ZPS_EclipseWardEffect.pex` + Starling Tinker textures/trim meshes + Deathbinder belt textures (generated, not committed)
- **Block:** `0x800–0xAF0`, `0xB00–0xBBF`, boss loot lists `0xBC0–0xBCD`, temper recipes `0xC00–0xC3C` (block to `0xC7F`) (placed refs `0xA80–0xACF`/`0xB40–0xB5F` retired)

Curator's request (2026-11-19): one unique armor set per Prophecy tree on ten Nexus armor mods' meshes (installed in Ultra, their plugins **unticked**; Woodland Wizard's BSA assets extracted loose; Master Thief = its 3BA-CBBE file only, men's meshes identical to Vanilla 4k). Names are the curator's (Lightborn Penitent / Banner-Bearer / Bloodsworn / Powder Duelist / Starseer Ranger / Grovewarden / Veilwalker / Dust Pit Brawler / Eclipse / Starling Tinker). Pieces run Enderal's `_00E_ArmorSetScript`; its counters are **Prophecy's** `ZP_SetCount_* 0xB7B–0xB85` (never move: read by ID in Rage DLL 1.14.0, Darkness DLL 1.6.0 and the turret script), so each set's last tier (4 pieces, Brawler 3) is generated into Prophecy's records/DLLs. Masters Flintlock Overhaul + Prophecy, and EGO since 2026-12-07. **Each set drops from a unique endgame boss since 2026-12-07** (curator: "put all the armors on unique endgame bosses instead of just laying around"; until then laid out in 12 dungeons, its refs and cell overrides retired, the placement tools in commit `9a4517fb`): 14 bosses (the Faith and Rage light variants on bosses of their own; table in the doc, reasons in `tools/bosses.py`: level 35+ `ActorTypeBoss`, placed once, EGO wins, can die), each boss's EGO NPC record **owned**, only DeathItem → a Use All list of its own loot + its set; `tools/00-scan-bosses.py` → `02-boss-loot.py`; picks approved by the curator the same day; unverified in game. **Counted pieces are enchantable (2026-12-07) and temperable at the armor workbench (2026-12-08, 61 recipes in `tools/01`'s `TEMPER`: heavy = Shadowsteel, light leather = 3 hard leather, Tinker = Starling ingot, cloth = 2 hard leather); extras neither.** **Eclipse III (2026-12-11): while the wearer light or power attacks with the attuned Arcane Bladestaff, Spell Ward Rank IV (the rework's bubble) surrounds them (a 0.1 s `IsAttacking` poll while the staff is drawn; never cast events: other mods' idle clips send `PIE`) (`ZPS_EclipseWardEffect` on `000A27`, No Distractions' pattern; fever discount kept, **Blink Step free removed**: Prophecy's `blink_power` has no set condition since); unverified.** Ships in Patch Collection since 2026-12-06 (the standalone MO2 mod is unticked; deploy into both; plugin right after Owl Bow, before DynDOLOD/Occlusion/Vyn Full Extend). **Starling Tinker in Starling gold** (curator 2026-11-20, picked from renders): 18 own texture sets `0xAD1–0xAE2` swapped by model alternate textures (Sunrise's gold recipe, Complex Material; leather 0.7; the red hood, scarf and waist sash black), boots' fur hidden by a transparent set, a skinned gold boot trim as a second addon `0xAD0`; Homebrew Dwemer's meshes never modified (author Bottlesda: ask before forks/asset use); `tools/03` then `01`; needs Patch Collection (Sunrise's gold); `*\hbr\*` + `*\zenderal\prophecysets\*` in PGPatcher's blocklist. **2026-11-29 (curator):** **Arcane Archery = Spellstrider Armor** (2026-12-06, the curator's archive, own MO2 mod, its plugin unticked; was Scout HDT-SMP, now unticked; same IDs, Cloak + Neck Gaiter extras; a friend's unreleased mod, used with their OK; its 67 used files (~600 MB) ship in Patch Collection, `tools/05` copies them; standalone mod unticked), Sorcery = Desert Trader (the mod picture's palette mix, per sex: `MIX`), **Faith heavy = our Knight of the Path (read from its YAML, `SOURCE_DIRS`) + Lifesworn as its light variant** (2026-12-06; refs `0xB58–0xB59`; needs the Knight of the Path MO2 mod + ERA; **masters `Zenderal - Knight of the Path.esp`**: its shield `000811` drops with the heavy pieces, `02`'s `FOREIGN`), Druidic = Flora Druid, Rage heavy = Wild Boar Hunter + **Gorm as its light variant** (per-piece type, `LIGHT_VARIANT`; 9 pieces), new **Necromancy set Deathbinder** = Ebonwraith 2.0 robes + SMP patch (`0xB00–0xB3F`; tier III in Prophecy's `ZP_WillingSacrificeEffect`, counter `0xB85`; its belt names the paid CC Daedric Mail Enderal lacks: own texture `0xAF0` from `tools/04`, swapped by the **SMP meshes'** shape indices), and the **Vanguard** = Fluted Armor as a set outside the trees (own counter `0xBB8`, stamina/damage tiers, `0xB80–0xBBF`); Eclipse Mage Outfit + Woodland Wizard Robes disabled in Ultra. 77 pieces drop from 14 bosses. Source mods are required, never redistributed (curator: "perms should not matter"); credit their authors. Generated (`tools/01`, `02`, `04`). Unverified in game

- **Status:** built and laid out 2026-11-19; Sorcery, Druidic and Rage re-sourced, Necromancy's set and the
  Vanguard added 2026-11-29 ([below](#2026-11-29-re-sourced-sets-necromancy-and-the-vanguard)). **Since 2026-12-07
  every set drops from a unique endgame boss** instead of lying in a dungeon
  ([Which boss drops each set](#which-boss-drops-each-set-2026-12-07)). The binary reads back as intended (Spriggit
  round trip). xEdit not run. **Unverified in game.**
- **Shape:** patch, ESL, HEDR 1.7. New records `0x800–0xA7F` (ten sets, `0x40` each), `0xB00–0xB3F` (the eleventh,
  Necromancy) and `0xB80–0xBBF` (the twelfth, the Vanguard); the Starling Tinker's trim addon and texture sets
  `0xAD0–0xAE2` (block to `0xAEF`); the Deathbinder's belt texture set `0xAF0`; the bosses' loot lists `0xBC0–0xBCD`;
  the temper recipes `0xC00–0xC3C` (block to `0xC7F`).
  **Retired, never reuse:** the placed refs of 2026-11-19 to 12-06, `0xA80–0xACF` and `0xB40–0xB5F` (`02-boss-loot.py`
  fails if a record takes one). Overrides: the 14 boss NPC records (EGO's, only DeathItem changed; this plugin
  **owns** them). Two scripts, `ZPS_BannerRallyEffect` and `ZPS_EclipseWardEffect`.
- **Masters:** Skyrim.esm, Update.esm, Enderal - Forgotten Stories.esm, `Enderal SE - Gameplay Overhaul.esp` (since
  2026-12-07: the bosses' records are EGO's), `Zenderal - Flintlock Overhaul.esp`, `Zenderal - Knight of the Path.esp`
  (since 2026-12-06: the Faith boss drops its shield), `Zenderal - Prophecy.esp`. It loads after all of them (the
  masters enforce it). Nothing else in Ultra touches the 14 bosses (`00-scan-bosses.py`).
- **Ships in:** its own MO2 mod `Zenderal - Prophecy Armor Sets` (deployed 2026-11-19), ticked in Ultra with its
  plugin right after `Zenderal - Owl Bow.esp` (MO2 had appended it after Vyn Full Extend, which must stay last;
  profile backup `E:/Zenderal-backups/2026-11-19-prophecy-sets-tick/`). The co-op profile gets it when it is
  rebuilt from Ultra. Before the next compile it needs a Wabbajack Include rule or a move into Patch Collection.
  **By 2026-12-06 it was in Patch Collection** (same file, and the standalone mod unticked in Ultra and co-op): the
  live copy is Patch Collection's. Deploy into both folders so they stay identical.
- **Needs:** the third-party armor mods below, installed with their own plugins **unticked** (their meshes and
  textures only). The Faith set's heavy pieces also need the MO2 mods `Zenderal - Knight of the Path`
  (the meshes) and `Enderal Remastered Armory Part 1` (their textures), both ticked in Ultra. It also needs
  Prophecy's set counters, so it needs a Prophecy build from 2026-11-19 or later.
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
| Faith | Lightborn Penitent | Knight of the Path (our own: ERA Part 1's Righteous Path remaster, [`KnightOfThePath`](KnightOfThePath.md)), heavy; Lifesworn Vestiges (136837) + SMP patch its light variant (2026-12-06; Lifesworn was the heavy set from 2026-11-20, light the day before) | heavy + light | Plate Helm, Plate Cuirass, Gauntlets, Sabatons (heavy) / Helm, Gambeson, Gloves, Boots (light) (+ Cloak) | magic resistance +10% | Light Magic (Restoration) +15% | Smite twice as often; Consecrate Dead heals +50% |
| Glory | Banner-Bearer | Landsknecht Set (198349) | heavy | Helm, Harness, Gauntlets, Sabatons (+ Beret) | Stamina +30 | power attacks cost 20% less Stamina | 3+ enemies within 400 in combat: melee +10% damage |
| Rage | Bloodsworn | Wild Boar Hunter Armor (123933), heavy; Gorm Armor (119257, Fuse00 HDT-SMP) its light variant (2026-11-29) | heavy + light | Horned Helm, Cuirass, Gauntlets, Greaves (heavy) / Ram Helm, Coat, Bracers, Boots (light) (+ Fur Cloak) | Health +30 | below half Health, melee +15% | Rage builds 20% faster (curator's figure) |
| Firearms | Powder Duelist | Inquisitor HDT-SMP (73980) | light | Hat ×4 variants, Coat, Gloves, Boots (+ Cape) | muskets +10% crit chance | pistols and muskets +10% damage | Ricochet Rounds +20% chance |
| Arcane Archery | Starseer Ranger | Spellstrider Armor (the curator's archive, 2026-12-06; was Scout HDT-SMP 160961) | light | Hood, Tunic, Gauntlet, Boots (+ Cloak, Neck Gaiter) | Mana +30 | bows +10% damage | Arcane Arsenal's elements +50%; Andrasta's Owl drains twice as much |
| Druidic | Grovewarden | Flora Druid (149385) (2026-11-29; was Woodland Wizard Robes) | cloth | Antlered Helm, Bark Cuirass, Gloves, Boots (+ Totem) | Mana regen +20% | Health regen +25%, poison resistance +15% | one more commanded ally; melee attackers take 15% back |
| Shadow | Veilwalker | Master Thief Armor (141700), black | light | Hood, Leathers, Gloves, Boots (+ Mantle, Belt, Scabbard, Knife Sheath) | Sneak 10% more effective | dagger sneak attacks ×1.5 | Darkness gathers 50% faster |
| Martial Arts | Dust Pit Brawler | Adventurer's Tunic (131889), sleeveless red | light | Tunic, Wraps, Boots | unarmed +8, Stamina regen +25% | **(3 pieces)** Iron Fist 15% of Stamina; Invoker every 5th hit | — |
| Sorcery | Eclipse | Desert Trader (182118), the mod picture's palette mix (2026-11-29; was Eclipse Mage Outfit) | cloth | Hooded Scarf / Scarf, Garb, Gloves, Boots (+ Trousers, Mantle (women)) | Mana +40 | Elementalism (Destruction) +10% | Spell Ward (Rank IV) is up while attacking or power attacking with the attuned Arcane Bladestaff (2026-12-11, in place of Blink Step free) or a wand (2026-12-30); at 50%+ Arcane Fever all spells cost 15% less |
| Gadgets | Starling Tinker | Homebrew Dwemer Armor (185036) | light | Visor / Mask, Rig, Gauntlets, Boots | fire and shock resistance +20% | automatons do 25% less damage to you | Utility Droid heals twice as much; Clockwork Turrets fire 25% faster |
| Necromancy | Deathbinder (our name, 2026-11-29) | Ebonwraith - Dark Knight Armors 2.0 (172689), its robes, + HDT-SMP patch | light | Crowned Hood / Mask, Robes, Gloves, Boots | Health and Mana +20 | Entropy (Conjuration) +10% | A Willing Sacrifice's blasts deal 50% more damage |
| (none) | Vanguard (our name, 2026-11-29) | Fluted Armor SE (106381) + HDT-SMP patch (106791) | heavy | Helm, Fluted Plate, Gauntlets, Sabatons (+ Pauldron, Scarf) | Stamina +40 | Stamina regen +30%, power attacks cost 15% less Stamina | Stamina above half: melee +15% damage |

Armor ratings are EGO's forged-ladder light (15 / 34.5 / 13.5 / 14.5) or heavy (38 / 58 / 32 / 31) values for
head / body / hands / feet; cloth pieces have 0. Extras (in brackets) are clothing with no rating, weight 1 and value
300, and they **do not count** toward the set. **The counted pieces can be enchanted** (since 2026-12-07, curator:
"aren't enchantable but look to be so"): until then every piece carried `MagicDisallowEnchanting`, copied from
Enderal's own set pieces, but all 68 of those (base, FS and EGO's winning records) also carry an enchantment of their
own, and ours carry none (the bonuses come from the set script), so ours read as plain gear the enchanting table
refused. Their slot keywords take 43-71 of the list's enchantments each; `_00E_ArmorSetScript` counts the base form, so
an enchanted piece still counts. The extras keep the keyword: no enchantment's `WornRestrictions` list names their
slots, so the table would list them with nothing to apply. The Dust Pit Brawler has no helm, so its last tier comes at 3 pieces.

**The counted pieces can be improved at the armor workbench** (since 2026-12-08, curator: "the armors can't be
upgraded at workbench": the plugin had no recipe for any of them). `01-build-sets.py` writes one temper recipe per
counted piece (61, `ZPS_Temper_<Set>_<Piece>`, `0xC00–0xC3C` in set order) in Enderal's own shape, as FS's set tempers
and Knight of the Path's: workbench `CraftingSmithingArmorTable 0ADB78`, improvable while not enchanted OR with the
perk `05218E`. The material (`TEMPER` in the generator) follows the Enderal set of the same armor type and material
keyword, read from EGO's winning recipes: heavy steel plate = 1 Shadowsteel Ingot (the Order Warden's plate, Knight of
the Path), light leather = 3 `Leather02Strong` (the level-50 Venturer set, also light leather), the Starling Tinker
(light dwarven) = 1 Starling Ingot (Enderal's Starling armor), cloth = 2 `Leather02Strong` (the level-40 Wanderer's
hood, Selna's Wings). The extras stay untempered (cosmetic, no rating). The Faith set's Knight of the Path shield is
that plugin's own record and keeps its own temper recipe.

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
- **The Eclipse's ward with a wand (2026-12-30, curator: "make the Eclipse ward bonus work the same with wands"):** the
  same script and poll take a right-hand weapon with Hogwarts in Skyrim's `0_WarpTypeMagicWand 000892:Dovapotter.esp`
  once the talent Sorcerer's Wand (`000C6D`, Prophecy) is learned; the wand's elements are separate talents and are not
  asked for. Both forms come from `GetFormFromFile` (looked up again on each load): no master on `Dovapotter.esp`, and a
  save would not fill properties added to an effect that already runs. **A wand also counts `iState` 12 as attacking.**
  A held power attack is three MCO states (`MCO_PowerAttack.hkx`, read with hkxconv): the swing and the charge loop hold
  `IsAttacking` with a `BSIsActiveModifier`, the release (outro, where the charged spell fires) has none, so on
  `IsAttacking` alone the ward could drop at the release. `1hm_behavior` tags every right-hand attack of the player
  `iState` 12 around all three; recorded by ZenParryTrace it turns 12 as an attack starts and back to 0 or 6 as it ends,
  so it does not stick while idle. The staff keeps `IsAttacking` alone. **Beside Protego** (the wand's own ward,
  [`SorceryWand`](SorceryWand.md)): it carries `MagicWard` too, so no Eclipse ward rises while Protego is up; if the
  Eclipse ward rose first, both stand. Protego is never dispelled and runs its own 5 s, also past the attack.
- **The Eclipse's ward (2026-12-11, curator: "change the Eclipse set to auto Spell Ward (the bubble) when casting with
  the Bladestaff"):** tier III's text effect `ZPS_Eclipse_WardIII 000A27` (the marker's ID; `script()` kind in
  `tools/01`, `ECLIPSE_WARD`) runs `ZPS_EclipseWardEffect`: **the ward is up exactly while the wearer light or
  power attacks with the staff** (curator, the fourth round: "Ward should only be active while left clicking or power
  attacking"). While Prophecy's Arcane Bladestaff (`ZP_Bladestaff 000B95`) is drawn in the right hand and attuned
  (`000B97` 1-3 with its talent `000B9E–000BA0` learned, or 4) the script polls the graph every 0.1 s: `IsAttacking`
  on and `IsBashing` off with no `MagicWard` effect up casts `_30E_SpellSpellWard 0F858C` (Spell Ward Rank IV; Levin's
  Spell Ward Rework makes it the fire-and-forget bubble: 121 ward + 121 armor, 13 s) on the wearer, free, marked its
  own; `IsAttacking` off, Sheathe Begin (action 9) or the staff leaving the hand dispels it. The poll starts at End
  Draw (action 8), at a swing (0), at effect start and on load, and stops itself once the staff is not drawn and
  attuned. A ward that breaks or runs out mid-combo stays down until the attacks stop; a ward the player cast is
  never dispelled. Logs `[ZPS Eclipse ward] raised` / `dropped`. **History, all 2026-12-11:** the first build cast it
  on the moveset's Payload Interpreter `PIE` / `weaponSwing` events and let it run its 13 s (tested 10:09); "only
  during the staff casting, similar to the arcane archers ward" made it No Distractions' shape (raised on those
  events, dropped after two polls of 0.25 s without `IsAttacking`), then "it drops as soon as not attacking" a 0.1 s
  poll; the 10:19 test showed it raised every second or two **while idle**: other mods' idle and movement clips send
  `PIE` events too (the staff's own idle clips carry none), so cast events are no longer used. The rework's
  `ANDR_ShellDispellScript.OnEffectFinish` logs `Cannot call Stop() on a None object` after each dispel (its own
  script, harmless). The fever discount stays; **Blink Step free is
  gone** (curator, same day: "fever discount is fine, remove the blink step"): Prophecy's `blink_power` is back to
  its pre-2026-11-19 record (every effect needs Mana >= 35, no set condition).

## Tier III: the talent half

| Set | Where | How |
|---|---|---|
| Lightborn Penitent | Smite hit spell `000A66` | two exclusive effects: random < 15 while the counter < 4, random < 30 while ≥ 4 |
| Lightborn Penitent | Consecrate Dead's heal `000A41` | its two restore effects again at half magnitude (15), gated |
| Dust Pit Brawler | Iron Fist `00081F` | a second `ModAttackDamage` entry, +0.05 of Stamina, gated (≥ 3) |
| Starseer Ranger | gun hit spell `000910` | each element's contact damage again at 5, gated |
| Starseer Ranger | owl strike `000985` | the drain effect twice, the second gated |
| ~~Eclipse~~ | ~~Blink Step `000E52:Shatterveil.esp`~~ | removed 2026-12-11 (the set's ward replaced it): Blink Step costs its 35 Mana again |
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
- **Spellstrider Armor** (2026-12-06): a friend's unreleased mod, used with their OK; from the curator's `SpellstriderArmor.zip`, an MO2 mod folder zipped after
  its FOMOD (HDT-SMP tunic physics, glowing hand mark; `meta.ini` has no Nexus id). Extracted into its own MO2 mod
  `Spellstrider Armor` without the archive's `meta.ini` (written anew) and a stray `PyFFI-2.2.3` wheel left inside
  `meshes/`. Ticked in Ultra and co-op where Scout HDT-SMP Armor was, Scout unticked (no set uses it any more;
  folder kept); its `SpellstriderArmor.esp` listed unticked (profile backup
  `E:/Zenderal-backups/2026-12-06-spellstrider-set/`). Serialized to `reference/mods/SpellstriderArmor`.
  **The same evening its files moved into Patch Collection** (below) and the standalone MO2 mod was unticked again
  in both profiles, its plugin lines removed (backup `E:/Zenderal-backups/2026-12-06-spellstrider-fold/`); the
  folder stays as the source to copy from.

These mods ship to players through Wabbajack (downloaded from Nexus). Our plugin only points at their paths and
copies none of their files, as with Pretty's models. **The exception is Spellstrider Armor**, which is on no mod site.

## Which boss drops each set (2026-12-07)

Curator: "put all the armors on unique endgame bosses instead of just laying around" (the same day, just before, the
Faith and Rage light variants were to get dungeons of their own: "place the light armor variants in different
dungeons"; that build was never deployed, and its idea lives on as their own bosses). Every piece of a set, counted
pieces, alternative heads and extras alike, is in the boss's **death item**: a Use All leveled item
`ZPS_<set>_BossLoot` holding the boss's own death item first (three have one), then one of each piece. The death item
is handed out at death, so the boss never wears the set. The Faith and Rage sets are split: the light variant
(`LightArmor` pieces, and the extras whose model lies in their folder: the Lifesworn cloak) drops from a boss of its
own, `'<set>.light'` in `tools/bosses.py`. 14 bosses, 77 pieces.

| Set | Boss | Level | Where | Drops |
|---|---|---|---|---|
| Lightborn Penitent, heavy | Archivist `144815` (draugr warrior) | 45 | Destroyed Abbey, Basement | Knight of the Path plate ×4 + its shield + his own loot |
| Lightborn Penitent, light | Sister Celea `01C6B4:FS` (block master) | 35 | Duneville's Crypt, bounty | Lifesworn ×4 + cloak |
| Banner-Bearer | Expedition Leader Melren `036A1D` | 65 | Old Iniath, Glacial Pass | 5 |
| Bloodsworn, heavy | Ralaf Crocco `14F5A3` (barbarian) | 45 | Undercity, Tarpit, bounty | Wild Boar Hunter ×4 + fur cloak |
| Bloodsworn, light | The Manhunter `01C6B6:FS` (giant) | 40 | Vyn, bounty | Gorm ×4 + its own loot |
| Powder Duelist | Malgor `13F2E8` | 40 | Powder Mines, Sulfur Stillhouse | 8 (hats) |
| Starseer Ranger | Poldir `1497FC` (elven conjurer) | 40 | Hermit Cave, bounty | 6 |
| Grovewarden | Esartira `1357BD` | 35 | Goldenforst, Princess Dal'Marak's Grave | 5 |
| Veilwalker | Urtas `148756` | 55 | Thalgard, Myrad Hall | 8 |
| Dust Pit Brawler | Mogar Bitterstone `13B902` | 40 | Kynea Grotto | 3 |
| Eclipse (Sorcery) | Bordam `0211C0` (high elf conjurer) | 60 | Vyn, the north-west coast | 7 |
| Starling Tinker | Nehrimese Scientist `1501A2` | 55 | Old Hatolis, Ice King's Hall | 5 |
| Deathbinder | The Experimenter `03D7D0` (necromancer) | 60 | Fortress Rockwatch | 5 + his own loot |
| Vanguard | The Colossus `03D822` | 70 | Vyn, a north-west summit | 6 |

**How they were picked** (`tools/bosses.py`, which says why for each): from the 91 `ActorTypeBoss` NPCs (Enemy
Threat's list) at level 35 and up, those whose base record is placed exactly once (a death item rides on the base:
every placed copy would drop the set; counted over Skyrim.esm + FS cells and worldspaces) and is no other NPC's
template, whose winning record is EGO's (Flintlock Overhaul, UCR × EGO and Unresolved References Cleanup own nine
others: one owner per record), that can die, and that no quest spawns (Ryneus, the Avatar, the Ishyian ghost left
out). None is one of Enemy Threat's adds. Matched to the sets by class and place; the curator approved the 14
picks the same day ("Keep them"). **The four bounty targets** (Celea, the Manhunter, Poldir, Ralaf Crocco) carry Essential in EGO's 2.0-era
record (Enderal 2.1's own says Protected); the bounty target script `_00E_NQ_Bounty01_TargetScript` calls
`SetEssential(false)` when the quest enables them, so they die (read, not tested).

**How it is generated:** `01-build-sets.py`, then `00-scan-bosses.py` (the live load order's chain per boss →
`bosses.json`), then `02-boss-loot.py`: it copies each boss's winning record verbatim from its serialization
(EGO's `reference/mods/EGO`; it refuses a winner it does not read, and a templated record), points `DeathItem` at the
list (inserted between Factions and Voice where EGO's record has none), and asserts that every armor of the plugin
drops from exactly one boss, that every form the new records name belongs to a master, and that no record takes a
retired ref ID. Rerun `00` then `02` after EGO updates or when a plugin starts touching a boss.

The Inquisitor's hats named the worn (skinned) hat as their male world model, so a dropped hat drew wrong for
everyone but women: `01-build-sets.py` (`GROUND_MODEL_FIX`) gives both sexes the ground model `Inq_Hat_go.nif`.

### Until 2026-12-07: laid out in dungeons (retired)

From 2026-11-19 the curator had chosen "placed in the world", one cell per set from two shortlists ("My picks"),
the pieces **laid out** rather than in a chest: placed references of the armor records (`0xA80–0xACF`, then
`REF_MORE` blocks from `0xB40`), lying still, plus twelve CELL header overrides copied verbatim from their winners.
The tools (`places.py`, `00-scan-cells.py`, `02-place-sets.py`, `cells.json`) were removed on 2026-12-07; they are in
commit `9a4517fb` if a set is ever to be placed again. Their notes:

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
- `02` wrote a top-down render of each layout to `tools/layouts/` and asserted each piece's mesh, read back from the
  record's placement, lay where the layout put it.
- A save that loaded one of those cells may still hold its refs; their IDs stay retired.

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

## 2026-12-06: the Faith set's heavy and light variants

Curator: "make our Knight of the Path the Faith set armor for heavy and the current one we have for Faith as the
light armor version". The Lightborn Penitent is now built like the Bloodsworn:

- **Heavy:** our own [`KnightOfThePath`](KnightOfThePath.md) records (ERA Part 1's Righteous Path remaster), read
  from `src/KnightOfThePath/KnightOfThePathESP` (`SOURCE_DIRS` in `01`: a source that is one of our plugins, not a
  `reference/mods` serialization). Its four addons are copied as for any source mod; this plugin does not master
  Knight of the Path, it only names its mesh paths (`armor\zenderal\knightofthepath\`, shipped by the MO2 mod
  `Zenderal - Knight of the Path`, textures from ERA). Plate Helm `0x810`, Plate Cuirass `0x811`, Gauntlets `0x812`,
  Sabatons `0x813`. The shield is not a set piece (the generator makes armor pieces only); see the next bullets.
- **Light:** Lifesworn Vestiges, the same piece names (so the same EditorIDs) with `LIGHT_VARIANT`: Helm `0x814`,
  Gambeson `0x815`, Gloves `0x816`, Boots `0x817`; the Cloak extra `0x818`.
- **IDs moved:** the Lifesworn pieces were `0x810–0x814` and their addons `0x800–0x804`; the heavy pieces took those
  IDs. A test save holding an old Lifesworn piece now holds the heavy piece of that ID. Nothing outside this plugin
  names a piece's ID (Prophecy's tier III reads the counter `ZP_SetCount_Faith`).
- **Placed:** all nine round the loot chest in Monastery Westgard, and **Knight of the Path's own shield** `000811`
  beside them (curator: "Yes, place it" once its forge recipe was gone; its only source). **Since 2026-12-07 they
  drop from bosses instead:** the heavy pieces and the shield from the Archivist, the light pieces and the cloak from
  Sister Celea ([Which boss drops each set](#which-boss-drops-each-set-2026-12-07)). `02-boss-loot.py`'s `FOREIGN`
  puts a record of another of our plugins in a set's loot, so this plugin masters Knight of the Path. The shield
  keeps the Forged Righteous Path shield's stats and its temper recipe.
- Deployed 2026-12-06 into `Zenderal - Prophecy Armor Sets` (backup `E:/Zenderal-backups/2026-12-06-faith-set-knight/`).
  Knight of the Path's forge recipes were removed the same day (curator: "Hide the recipes"), so the heavy look is
  this set's alone; its tempering stays. Unverified in game.

## 2026-12-06: the Arcane Archery set on Spellstrider Armor

Curator, with the archive: "make this the Arcane archer armor set". The Starseer Ranger keeps its name, tiers and
IDs; only its look changed, from Scout HDT-SMP to **Spellstrider Armor**: a hooded midnight-blue tunic with steel
arm and leg plates, belts and SMP skirt, one plate gauntlet on the right hand and the bare left hand carrying the
glowing mark, and an SMP cloak.

- **Pieces:** Hood `0x910` (`SpellstriderHoodPlain`), Tunic `0x911` (`SpellstriderCuirass`), Gauntlet `0x912`
  (`SpellstriderBracers`), Boots `0x913`; extras (not counted, clothing) Cloak `0x914` and Neck Gaiter `0x915`
  (the mod's slot-44 mask). Addons `0x900–0x905`; the mod's Khajiit/Argonian/beast addons are dropped by `BEAST`.
  The mod made its boots and gauntlet heavy and its tunic light; all four are light here, at the set's stats.
- **IDs reused:** `0x910`/`0x913` keep their EditorIDs; the Jerkin and Bracers became the Tunic and Gauntlet under the
  same IDs, so a test save's old Scout piece is now the Spellstrider piece of that slot.
- **Placed:** six refs `0xAA0–0xAA5` round the loot chest in Old Soltyris, Firmament; since 2026-12-07 the six drop
  from Poldir instead.
- **Assets checked:** every texture the meshes name is in the mod or in the game's BSAs (the cuirass's cubemaps are
  vanilla `Skyrim - Textures3.bsa`), except the hood's env mask `textures\leiteuhtelves\necrohood_m.dds`, which no
  mod ships; the hood's shader has environment mapping off, so it is never read. The meshes carry no body shape (the
  gauntlet's bare hand is a skin-tint shape). The cloak has only a men's mesh, which the mod uses for women too.
  Its gauntlet addon has no first-person model (the world model is drawn).
- Deployed 2026-12-06 into Patch Collection and `Zenderal - Prophecy Armor Sets` (backup
  `E:/Zenderal-backups/2026-12-06-spellstrider-set/`). Unverified in game.
- **Whose it is:** a friend of the curator's, unreleased; the friend gave the curator access to use it (2026-12-06).
  It is on no mod site, so Wabbajack could not fetch it. **The curator chose to fold it into Patch Collection**
  (2026-12-06, over hosting the archive): the 67 files the set uses, byte for byte (md5-checked), at their own paths
  `meshes\Spellstrider\` (18 MB) and `textures\Spellstrider\` (580 MB): the worn models (both weight halves, men and
  women, first person), the ground models, the two SMP XMLs and every texture those models name. Left out: the 22
  Khajiit/Argonian meshes (the set drops those addons), the mod's plugin and its `meta.ini`. The list does not need
  the standalone mod any more (the placement then read the meshes from Patch Collection: same output).
  To refresh after the friend updates it: replace the standalone folder, then copy the used files again
  (`tools/05-fold-spellstrider.py --copy`: lists them from the set's records, copies what changed). The textures are the
  mod's 4k originals (22 MB each); halving them would cut ~430 MB, not done (the friend's files are shipped as they
  are). Credit the friend by the name they choose.

## Open

- The in-game test (the plugin and Spellstrider Armor's files are in Patch Collection since 2026-12-06), and the
  friend's name for the credits.
- The boss drops (2026-12-07): kill a boss (`player.moveto` its ref, or `kill` it) and check its corpse holds its
  set; the four bounty bosses only once their bounty is taken. Picks approved by the curator 2026-12-07.
  Deployed 2026-12-07 into Patch Collection and `Zenderal - Prophecy Armor Sets` (backup
  `E:/Zenderal-backups/2026-12-07-sets-boss-loot/`).
- The enchanting (2026-12-07): take a counted piece to an arcane enchanter; it should be listed and take its slot's
  enchantments, and still count toward its set once enchanted. Deployed the same day into both folders (md5
  `79ffce09462b`; the deployed plugin's serialization differs from the last build only in the 61 keyword lines; backup
  `E:/Zenderal-backups/2026-12-07-sets-enchantable/`).
- The tempering (2026-12-08): take a counted piece to an armor workbench; it should be listed with its material, and
  an enchanted piece only with the perk. Built md5 `a2f03d9f88b4`; its serialization differs from the deployed
  `79ffce09462b` only by the 61 new recipes. Deployed the same day into both folders (backup of the old one
  `E:/Zenderal-backups/2026-12-08-sets-temper/`).
- The Eclipse's ward (2026-12-11): wear 4 Eclipse pieces, attune the Arcane Bladestaff, swing in third person: the
  bubble should rise as a light or power attack starts and fade as soon as the attacks stop (or at once on
  sheathing), never while standing, walking or bashing; a combo longer than 13 s or one that breaks it goes on
  without it; unattuned (plain melee) or another weapon, nothing. If `IsAttacking` dips between chained MCO attacks, the bubble flickers mid-combo: watch for it. The
  10:09 test (log) ran the first build: raised every ~14 s, held its full 13 s. `[ZPS Eclipse ward]` in the Papyrus log. A save already
  wearing 4 pieces gets the script once a piece is unequipped and re-equipped. Built md5 `a4144b40cc0d`; its
  serialization differs from the deployed `a2f03d9f88b4` only in the Eclipse tier III spell and its two effects.
  Deployed the same day with `ZPS_EclipseWardEffect.pex` into both folders (backup
  `E:/Zenderal-backups/2026-12-11-eclipse-ward/`). Later the same day Blink Step free was dropped: sets md5
  `097ea4197795` (text only), Prophecy md5 `d358da624300` (only Blink Step `000E52` differs from the deployed
  `078d0474d8be`; ZenProphecyUI.json unchanged), both deployed, backup `E:/Zenderal-backups/2026-12-11-eclipse-no-blink/`.
  Check that Blink Step with all 4 Eclipse pieces now costs 35 Mana. Later still, the ward only while casting: sets
  md5 `5824b6aa18e3` (text only) + the script, `.pex` md5 `a63f2633e4da`, both deployed into both folders, backup
  `E:/Zenderal-backups/2026-12-11-eclipse-ward-during-cast/`. Then dropped as soon as not attacking (0.1 s poll, no
  grace): sets md5 `44aba92d0709` (text only), `.pex` `539e9f9d8ac2`, both folders, backup
  `E:/Zenderal-backups/2026-12-11-eclipse-ward-asap/`. Then attacks only (the poll, no events): sets md5
  `c63bdc1c5630` (text only), `.pex` `5faaa277bac5`, both folders, backup
  `E:/Zenderal-backups/2026-12-11-eclipse-ward-attack-only/`.
- The Eclipse's ward with a wand (2026-12-30): 4 Eclipse pieces, Sorcerer's Wand learned, a wand in the right hand.
  The bubble should be up during light attacks, tapped and held power attacks (charge and release) and the sprint attack,
  and gone while standing, walking or dodging; the log says `[ZPS Eclipse ward] raised (wand)`. A standing held attack
  with Protego learned shows Protego's bubble instead of or over it. Without the talent, nothing. The staff as before.
  Built: sets md5 `62dc9d6c9d4e` (differs from the deployed `c63bdc1c5630` only in the tier III text), `.pex`
  `bc0fc6f3615c`; backup `E:/Zenderal-backups/2026-12-30-eclipse-ward-wands/`. Deployed the same
  day into both folders once the game had closed.
- Permissions: **curator's decision (2026-11-29): "We still should require the original mods so perms should not
  matter."** The list installs every source mod from Nexus through Wabbajack, and this plugin only names their mesh
  and texture paths; none of their files are copied, modified or shipped (the belt and Starling Tinker textures are
  our own). Credit each author in the list's credits. For the record, the pages read: Desert Trader (SmolSaltLemon)
  and Ebonwraith (LeiteUHT) allow asset use with credit; Flora Druid, Wild Boar Hunter Armor and Master Thief Armor
  (FafnyB) ask to be asked before asset use; Homebrew Dwemer (Bottlesda) before forks.
- Desert Trader Vanilla Refit: installed and enabled in Ultra 2026-11-29 (directly below Desert Trader in MO2;
  profile backup `E:/Zenderal-backups/2026-11-29-desert-trader-refit/`); the in-game look of the Sorcery set on a
  man is untested. The co-op profile gets it when it is rebuilt from Ultra.
