# UnresolvedRefsCleanup

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Unresolved References Cleanup.esp`
- **Block:** none

**Its copy of a winning record outlives every later patch of ours (it loads after them): when a Zenderal plugin overrides a record it carries, regenerate.** Removes 1272 refs (594 records, full regeneration 2026-12-29; the counts after this sentence are from 2026-11-11) to forms nothing defines (Skyrim/DLC leftovers in ported mods: Apocalypse, Kittytails' packs, Dynamic Impact, Deflection, AOS…) from 511 winning records (2026-11-11; conditions deliberately left alone: a condition on a missing form is false, dropping it would make it true), so xEdit/DynDOLOD load clean. **Load LAST; regenerate (tools 00a→00b→01) when a winning plugin changes.** Generated

- **Source:** `src/UnresolvedRefsCleanup/` (generated: `tools/00a-serialize-all.py` → `00b-find-unresolved.py` → `01-build-unresolved-cleanup.py`)
- **Ships:** `Zenderal - Unresolved References Cleanup.esp` (ESL), loaded **last**
- **FormID block:** none (overrides only)
- **Status:** built and round-trip clean. With it loaded, a whole-load-order scan finds **0** unresolved
  references in winning records. Deployed 2026-10-21; DynDOLOD not yet re-run.

## Why

DynDOLOD stopped on 2026-10-21 with *"Unresolved FormID [000A2738] … Apocalypse - Magic of Skyrim.esp
WB_Dreamscape_Container"*. DynDOLOD and xEdit stop on the first such error. So instead of fixing one per run,
every enabled plugin in `Ultra` was serialized (tools/00a, ~20 min for 391 plugins) and every reference in a
**winning** record was checked against an index of all records the load order defines (tools/00b).

That found **529 references in 219 winning records** (534 in 222 after the Iron Golem cleaned copy was added on 2026-10-21). Nearly all are vanilla Skyrim / DLC forms left in mods
ported from Skyrim:

| Winning plugin | Refs | Winning plugin | Refs |
|---|---|---|---|
| Apocalypse - Magic of Skyrim (Enderal patch build) | 187 | DAR Rifles | 19 |
| Dynamic Impact - Slash Effects X | 60 | PG_1 (copies of upstream records) | 17 |
| Deflection | 40 | EVGAnimatedTraversal (its test cell `EVGMotionCourse`) | 16 |
| Audio Overhaul Skyrim | 35 | Wendigo creature mod | 13 |
| TaberuAnimation | 26 | 26 more plugins | 1–11 each |
| JS Knapsacks SE | 20 | | |

In game such references already resolve to None, so removing them changes no behaviour.

Not counted: engine-hardcoded IDs below `0x800` (for example PlayerRef `000014`), which Spriggit labels with
the referencing plugin's own name. They are resolved whenever the ID exists as a Skyrim.esm form.

## The fix

Each winning record is copied verbatim, and only the dead references go (tools/01):

| Reference shape | Action |
|---|---|
| bare list entry `- XXXXXX:File` (keywords, form-list items, outfit items, race lists) | entry dropped |
| reference on the first line of a list item, or inside one (container item, leveled entry, impact, alternate texture, perk, faction, spell effect, faction relation, recipe component) | whole item dropped (incl. its `Rank`/`Data`/`Count` lines) |
| scalar field (weapon/armour template, ingredient, sounds, music, image spaces, hit shader, explosion, …) | field cleared |
| placed object `Base` missing (EVG's test cell) | `Base` → `XMarker 000034` (invisible, valid) |
| key whose list/mapping became empty | key dropped (Spriggit rejects an empty sequence) |

A list item that is a record (`- MutagenObjectType`) is never dropped, and the generator refuses to proceed
if a removal would touch one. For cells, only the cell header and the affected placed objects are written,
with the `Cells/` group scaffolding. Exterior cells would be refused; none are affected.

Notable effects: Apocalypse's test-area NPC `WB_Kyrgar_Actor` loses 8 Skyrim perks and a Skyrim item.
`WB_ConjureAvengingWraith_Hood` keeps no armour addon, since all three were Skyrim ARMAs. One Apocalypse
leveled list (`WB_OathboundGuardian_Litem_Outfit`) is left empty. COBJ recipes whose component was a
missing Skyrim item lose that component. All of these were already broken in game.

Masters: Skyrim, Update, FS and the 37 other plugins the records reference or win from, in load order.

**Caveat:** 7 plugins failed Spriggit's post-serialize self-check, though their YAML was written and scanned:
EAM Apothecarii Monastery, HotKeySkill, Ark Bridge Overhaul + its EPPI patch, UndercityCutContent,
TempleCutContent and UndercityHome. If DynDOLOD flags one of them, check that plugin by hand.

**2026-10-22:** Loop's 8 gun recipes (`Pistol animation by Loop.esp`, their `HearthFires.esm` component) were
removed from this plugin by hand: Flintlock Overhaul now overrides them without that component (and hides the
crossbow ones), so a regeneration would no longer produce them. Its Loop projectile override stays.

## Regenerating

**Re-run whenever any winning plugin changes, and always after the other generated last-loaders.**

1. `python src/UnresolvedRefsCleanup/tools/00a-serialize-all.py <scratch>/all`
2. Copy this plugin's current YAML into `<scratch>/all/ZenderalUnresolvedReferencesCleanupesp`, or leave it
   out to regenerate from scratch.
3. `python src/UnresolvedRefsCleanup/tools/00b-find-unresolved.py <scratch>/all <scratch>/unresolved.json`
4. `python src/UnresolvedRefsCleanup/tools/01-build-unresolved-cleanup.py <scratch>/all <scratch>/unresolved.json`
5. Rebuild `RecordData.yaml`'s masters from the output's FormKeys and the winners, then deserialize.

## Helmet Toggle 2 removed (2026-10-26)

Helmet Toggle 2 was disabled for Read the Room. Its two ARMAs (`HT_ArmorInvisibleCircletAA 000846`,
`HT_ArmorInvisibleJewelryAA 000845`) and the master were dropped from the YAML by hand and the plugin rebuilt.
A full rerun (tools 00a→00b→01) reads `plugins.txt` and leaves HT2 out the same way.

## Mihail's Crystal Golem removed (2026-10-26)

The curator disabled `mihailcrystalgolem.esp`, so MO2 reported it as a missing master of this plugin. Its one record
(`mihailcrystalgolemraceImpactSet 000822`) and the master were dropped from the YAML by hand and the plugin rebuilt
(39 masters, 1 record fewer, same order). Every remaining master is enabled in Ultra. Backup:
`E:/Zenderal-backups/2026-10-26-crystal-golem-cleanup/`.

## Fuse00 Helga armor removed (2026-10-27)

`_Fuse00_ArmorHelga_CBBE` was tagged Ignore in the Wabbajack compile but still enabled in Ultra, so this plugin
mastered `_Fuse00_ArmorHelga.esp` and every Wabbajack install reported it as a missing master. The curator removed
Helga from the list (disabled in Ultra). Its one record (`_Fuse00_ChokerOutfitHelga 0083DC`) and the master were
dropped from the YAML by hand and the plugin rebuilt (38 masters, all enabled in Ultra). Nothing else in the list
masters Helga. Both installed copies replaced; backup: `E:/Zenderal-backups/2026-10-27-helga-removed/`.
**Before regenerating, check that no enabled plugin is on the compile's Ignore list** — an ignored mod that this
plugin masters ships as a missing master.

**The copy that loads is Patch Collection's.** In Ultra the standalone `Zenderal - Unresolved References Cleanup` mod is
disabled; `Zenderal - Patch Collection` ships the same `.esp`, so a rebuild only reaches the game once that copy is
replaced too (done 2026-10-26, backup in `.../patch-collection/`). Saves made near the Crystal Forest while the golem
mods were installed still crash on load (Engine Fixes in region-sound code, then Oxygen Meter 2 on a null player):
their loaded crystal elementals use the removed golem forms. Older saves load. Reinstalling the two golem mods from
MO2's downloads would bring those saves back.

## Beard Mask Fix's cowl dropped (2026-11-29)

Its `DBArmorHelmetSP 0E1F17` was Beard Mask Fix's Skyrim Ancient Shrouded Cowl, which in Enderal is the Eye of the
Scarlett Night; loading last, it would have won over [`ScarlettNightHoodFix`](ScarlettNightHoodFix.md). Dropped from
the YAML by hand and the plugin rebuilt: 511 records, exactly `0E1F17` fewer, same 48 masters (`BeardMaskFix.esp` is
still needed by `05ABC4`). A full rerun leaves it out by itself, since the fix's record has no unresolved reference.
Deployed to Patch Collection; previous copy in `E:/Zenderal-backups/2026-11-29-scarlett-night-hood/`.

## Regeneration after Pretty 2.1, and two scan fixes (2026-11-11)

This was a full rerun (00a → 00b → 01) after the Pretty Enderal Armory 2.1 update and the other regenerated patches.
It is now **1192 references in 511 winning records** (it was 529 in 219), with 48 masters.

The growth has two causes:

- **Mods added since 2026-10-21:** Kittytails' cleaned packs (Aero, KittySpellPack01/02, Supernova,
  KittyClass_DarkWarrior), True Storms and others.
- **00b had been missing references.** It split each file into nested-record blocks at every
  `- MutagenObjectType: …` line, including script properties, conditions and effects. It skipped those blocks, and
  the last one ran to the end of the file. Everything after the first typed item went unchecked: Aero `000812`'s
  second effect, and script properties pointing at missing forms.
  - Now only real record items start a nested block: Placed*, NavigationMesh, Landscape and Cell.
  - **Conditions are still skipped, on purpose.** A condition on a missing form evaluates false in game, and
    dropping it would make it true.

01's "refusing to drop a record" guard had the same over-reach. It refused to drop an effect because of the
effect's own nested `ConditionFloat`, so it now checks for those record types too.

**Script properties pointing at missing forms are dropped.** The engine already fills them with None.

Verified: a rescan with the new plugin in place finds 0 unresolved references outside conditions. Deployed to
Patch Collection; the previous copy is in `E:/Zenderal-backups/2026-11-11-pretty-2.0/`. DynDOLOD and the game
are not re-run.

## Apocalypse - Enderal Patch 2.0 (2026-12-04)

Apocalypse 2.0 fixed some of the missing references itself, so four Apocalypse records changed under this plugin.
Kept as-is, their 1.x copies would have reverted 2.0's fixes and renames. A full rerun (00a → 00b → 01) wasn't
possible on the machine that did the update (00a/00b hardcode `E:\Zenderal`), so the generator's own rules were
applied to just these four records:

| Record | 2.0 change | Now |
|---|---|---|
| Herne `01186C` (NPC) | missing item `0139C0` replaced by `13E219` | **override removed**: nothing missing left |
| `WB_ConjureCraftlord_Outfit 123E5E` | `01394C`–`01394E` replaced by `138272`–`138274` | **override removed** |
| Entropic Assassin `073058` (was Dremora Assassin) | item `037C14` → `13E219`, renamed | 2.0's record minus `DeathItem 03AD80` (still missing) |
| Weeping Shade `08FDF5` (was Weeping Daedra) | renamed | 2.0's record minus `DeathItem 03AD80` and perk `0153CF` (both still missing) |

Every other Apocalypse/Triumvirate record this plugin overrides is byte-identical between 1.x and 2.0, and 2.0
introduces no new missing reference (its new `0493DF:Skyrim.esm` is Enderal 2.1's Mental Expert fever effect). The
next full rerun should reproduce these four results.

## Apocalypse 2.1.0 (2026-12-28)

Without a full regeneration, 4 MGEFs were brought in line with their new winners: `0F217F` (2.1.0's MinimumSkillLevel 75,
minus the missing `09E0C9`), and `085582`, `020FD4`, `085576`, now named Create Illusion like Magic Patches' copies.

## Full regeneration (2026-12-29)

Run on the curator's machine against the Ultra profile, after Apocalypse 10.4.1, Apocalypse - Enderal Patch 2.1.0, Triumvirate
2.0.1 and the 1.0 Magic Patches were installed: 00a (505 plugins, 33 minutes; the same seven as before cannot be
serialized) -> 00b -> 01, from scratch, with the installed copy of this plugin left out of the scan.

- **1272 references in 594 winning records.** It reproduces the hand-made results of 2026-12-04 and 2026-12-28: apart from
  the four records below, every record file already here came out identical.
- **4 overrides gone**, because their winners no longer hold a missing reference: Create Illusion's three effects
  `085582`, `020FD4`, `085576` (Magic Patches' copies win and are clean), and Heavenfall's DoT
  `000816:KittyClass_DarkWarrior.esp`. This plugin's copy of `000816` had been beating the curator's hit-art override.
- **90 new overrides:** 78 from `[FB] Dread Sovereign Armor.esp`, 10 from `Ghostlight.esl`, 1 each from `Supernova.esl`
  and Forgotten Stories. Masters 48 -> 50: `Ghostlight.esl` and `[FB] Dread Sovereign Armor.esp`, which must be quoted
  in `RecordData.yaml` (a YAML scalar cannot start with `[`).
- **20 references stay unresolved**, all in `PG_1.esp` (PG Patcher's output), which loads after this plugin and carries
  its own copies of 9 records: six Apocalypse armors `0DD9D1`-`0DD9D8`, `0A2F13:EAM`, and `0008CE`/`0008D0` of
  KittyClass_DarkWarrior. They were there before this run. A PG Patcher rerun with this plugin loaded should pick up the
  cleaned copies; not done.
- Builds and round-trips (588 files). Deployed to Patch Collection. Not loaded in xEdit or in game.
