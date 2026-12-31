# MeditationWaterFix

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Meditation Water Fix.esp`
- **Block:** none

Meditation worldspace (Akropolis `0A7FB9`) without water: its 18 cells had `HasWater` at height 0 just under the platforms, and Unified Water drew it as floating grey/purple sheets that popped with the camera. **Owns** the 18 cell headers (`ClassMenue 0A7FBC` forwarded from AmnesiaShrine) + Water for Enderal CS's WRLD (verbatim, mastered); load after both. Rerun `tools/01` when a plugin edits those cells. **v2 (2026-11-09): the water stays** (v1 removed it and bared the land); only each cell's default-height marker `3.4028235E+38` becomes an explicit 0, which Unified Water caches (it read the marker literally: empty cache, popping sheets). Generated. Verified in game

- **Source:** `src/MeditationWaterFix/` (generated: `tools/01-build-meditation-water-fix.py`)
- **Ships:** `Zenderal - Meditation Water Fix.esp` (ESL, HEDR 1.7). Masters Skyrim, Update, FS and
  `Water for Enderal CS.esp`. The live copy is in `Zenderal - Patch Collection`. **Must load after
  `Water for Enderal CS.esp` and `AmnesiaShrine.esp`.**
- **FormID block:** none (overrides only)
- **Owns:** the WRLD header `Akropolis 0A7FB9:Skyrim.esm` (Water for Enderal CS's, verbatim) and all 18 of its cell
  headers, including `ClassMenue 0A7FBC`
- **Status:** v2 (explicit water height 0, water kept) deployed 2026-11-09, **verified in game** the same day.

## v1 was wrong (2026-11-09)

v1 (below) removed `HasWater` and dropped the water to −30000. In game (curator, 2026-11-09) that showed the bare
land at −2048 as light-grey slabs, with dark water strips past the 18 cells: **the sea under the platforms belongs
there** ("the entire water is missing"). The claim below that vanilla shows no water there was never checked.

**v2:** every cell keeps `HasWater`. Only its water height changes, from the "use the worldspace default" marker
`3.4028235E+38` to an explicit `0`, which is the height the engine already used. **Verified in game 2026-11-09** (curator: "confirmed
fixed", after Regenerate Caches): one continuous sea, no sheets. So Unified Water's cache builder evidently reads
that marker as a literal height, which left `Akropolis_cache.wc` empty. Other worldspaces whose cells carry the marker
may show the same sheets; the same fix applies. After deploying: Bottled Shaders → Unified Water → Debug →
**Regenerate Caches**, then check the area. If the sheets still pop, the next suspect is the worldspace's grid origin
(cells start at −2, −1, the misalignment [`UnifiedWaterGridFix`](UnifiedWaterGridFix.md) handles for Vyn).

## Back on 2026-12-09: not this plugin

The sheets came back (curator's screenshot, 2026-12-09: sand-coloured, vanishing up close). This plugin still wins
every record, and Unified Water's `Akropolis_cache.wc` holds 39 entries, all at height 0. The 2026-11-09 verification
happened while [`UnifiedWaterGridFix`](UnifiedWaterGridFix.md)'s hook had failed. From its 1.5.2 (2026-11-10) the DLL
also rebuilt Akropolis's tiles, because the worldspace's cells start at −2, −1. ZenUnifiedWaterGrid 1.5.5 leaves every
worldspace but Vyn to Unified Water. Unverified in game. If the sheets stay with 1.5.5, untick the DLL's file once to
tell the two apart.

## Still there on 2026-12-26: Vyn's tiles

The sheets stayed with 1.5.5 (curator's recording). They are Vyn's lake and river tiles (heights 500 / 1280 / 2500 on
the same cell coordinates), left drawn after the worldspace change. ZenUnifiedWaterGrid 1.6.0 hides its Vyn water
nodes outside Vyn; see [`UnifiedWaterGridFix`](UnifiedWaterGridFix.md). Unverified in game.

## Why

Curator's report (2026-11-07): flat grey/purple sheets floated among the platforms and ruins of the meditation
worldspace, *A Strange Place* (`Akropolis`, where Memory Points are spent). They:
- popped in and out as the camera moved, like Vyn's sea before [`UnifiedWaterGridFix`](UnifiedWaterGridFix.md);
- could not be clicked in the console;
- stayed with the vanilla water toggle `tws` off;
- **vanished with Bottled Shaders' Unified Water disabled at boot (verified in game).**

The water comes from base Enderal:
- All 18 Akropolis cells carry `HasWater` with water height `3.4028235E+38`, which means the worldspace default, 0.
- The land sits at about −2048 (no landscape textures). Most placed objects are between z 140 and 390 (measured from
  `reference/base-2.1.4.4`). So the water lies just under the platforms.
- Vanilla shows no water there, and Unified Water draws it as sheets.
- Its cache for this worldspace is empty (`Akropolis_cache.wc`, 32 bytes).

`Water for Enderal CS.esp` overrides the WRLD, pointing its LOD water at its own `000800`. Nothing else in the list
overrides the WRLD.

## The fix

- **The cells:** each cell's winning header, without `HasWater` and with `WaterHeight` −30000, far below the land. The
  cell's refs, land and navmesh are not carried. Every cell's winner is base Enderal except `ClassMenue 0A7FBC`, which
  FS, EGO, `Akropolis_Camping.esp` and `AmnesiaShrine.esp` each override with the same header. The last of them,
  AmnesiaShrine (v4.00, MO2 mod `AmnesiaShrine_v4.00_sse`), is forwarded.
- **The WRLD:** Water for Enderal CS's record, verbatim, because the cells need their worldspace as a parent.
- **The generator asserts** that every cell loses exactly one `HasWater`, had the default water height, and that there
  are 18 cells.

Unified Water stays on everywhere else.

## Upkeep

The plugin overrides every Akropolis cell header, so a later plugin that edits one of them must be forwarded here.
Before re-running `python -I src/MeditationWaterFix/tools/01-build-meditation-water-fix.py`, re-serialize:
- `reference/mods/WaterForEnderalCS`
- `reference/mods/EGO`
- `reference/mods/AkropolisCamping` (`Akropolis_Camping.esp`)
- `reference/mods/AmnesiaShrine`

If a new mod edits Akropolis cells, add it to `OVERRIDES` in load order.

## To verify in game

With Unified Water **on**, enter the meditation area (the Prophecy/Memory Point space) and look around and below the
platforms with `tfc`: there should be no flat sheets. The perk stars and the ruins should look unchanged.

Bottled Shaders 1.0.27 (2026-11-09): `WaterCache.cpp/.h`, which reads each cell's water height (the default-height
marker this fix replaces), is unchanged from 1.0.22, so v2 still applies as is.
