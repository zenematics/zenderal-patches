# UnifiedWaterGridFix

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `ZenUnifiedWaterGrid.dll`
- **Block:** none

Unified Water's chunk lookup assumes LOD grids start at multiples of the chunk size (Tamriel); Vyn's starts at −69, −55 (`vyn.lod`), so each chunk got another chunk's tiles: water popped with the camera and strips at LOD borders. Detours-chained after Unified Water's `BGSTerrainBlock::Attach` hook, rebuilds misaligned chunks' tiles from Unified Water's own cache on the real cells (registered like Bottled Shaders' own code). **1.4.0 builds the tiles without the Depth flag `0x4`**: with it, whole tiles read zero thickness and showed only the seabed (cause in Bottled Shaders unknown). **1.5.0 hides a coarse chunk's tiles in quarters a finer chunk covers** (Unified Water moves the water off the terrain node, so the game no longer does; they fought the real water near the player); tiles never cross a quarter; also hooks `BGSTerrainBlock::Detach`. **1.5.1** (2026-11-09) ports Bottled Shaders 1.0.27's tile-registration race fix; live copy in Patch Collection. **Under 1.0.27 the Detours commit FAILED (log), so 1.5.1 never ran; 1.5.2 (2026-11-10) falls back to redirecting Unified Water's entry jump through an SKSE trampoline — check `ZenUnifiedWaterGrid.log` says `ok` after every Bottled update.** Needs Vyn Full Extend. Verified in game (1.5.1/1.5.2 unverified)

- **Source:** `src/UnifiedWaterGridFix/` (CommonLibSSE-NG, AE through Address Library, Microsoft Detours; `build.cmd`)
- **Ships:** `ZenUnifiedWaterGrid.dll` (MO2 mod `Zenderal - Unified Water Grid Fix`)
- **Pillar:** modern visuals
- **Log:** `My Games/Skyrim Special Edition/SKSE/ZenUnifiedWaterGrid.log`

## Why

[`ZenWaterTrace`](ZenWaterTrace.md) found it (2026-10-28). Bottled Shaders' Unified Water looks each terrain LOD chunk
up with `WaterCache::GetLODCoords`, which divides the chunk's base cell by the LOD level. That assumes chunks start at
multiples of their size, as Tamriel's do. Vyn's grid starts at cell **(−69, −55)** (`lodsettings\vyn.lod`). So every Vyn
chunk got the tiles of a different, 0-aligned chunk:

- tiles hang under the wrong node and vanish with it as the camera turns (692 of 919 tiles outside their node's AABB);
- where chunks of different LOD levels meet, cells get water twice or not at all (the strips).

The cache itself is complete once [`UnifiedWaterEnderal`](UnifiedWaterEnderal.md)'s plugin is loaded.

## What it does

At data load, if `CommunityShaders.dll` is loaded and `BGSTerrainBlock::Attach` (ID 30934/31737) already carries Unified
Water's Detours jump, it hooks the same function with Detours. Its hook runs Unified Water's hook first, then fixes the
result.

For a chunk that just attached whose base cell is **not** a multiple of its LOD level, it:

1. throws away the tiles Unified Water made;
2. rebuilds them from Unified Water's own disk cache (`<worldspace>_cache.wc`: the per-cell LOD4 entries, re-read when
   the file changes) for the chunk's real cells;
3. merges them like Unified Water (greedy squares of equal height and form above LOD4);
4. registers them like Unified Water: clone of `meshes\water\watermesh.nif`, `AddWater` then `pop_back`, the same
   shader flags;
5. hides LOD4 tiles over loaded water cells, by the same rule as Unified Water;
6. stretches the node's multibound in Z over lake heights.

If Unified Water found nothing for the wrong chunk and left the node on the terrain chunk, it takes the node the way
Unified Water does. Unified Water's detach hook then cleans up as usual (`waterAttached`).

Aligned chunks (all of Tamriel) are left alone. Bottled Shaders and its files are not modified.

## Status

Built 2026-10-28. Deployed as MO2 mod `Zenderal - Unified Water Grid Fix` (top of Ultra's `modlist.txt`), next to
`Zenderal - Vyn Full Extend` and Unified Water. **Verified in game the same day.** The curator says the sea no longer
pops with the camera. The log shows the hook found Unified Water's, 24,700 cache cells read, and chunks rebuilt (LOD8
and LOD16, some that Unified Water had left empty). [`ZenWaterTrace`](ZenWaterTrace.md) ran alongside for about
4.6 minutes at the coast: every one of 554 samples had **0 tiles outside their node's AABB and 0
`IN-VIEW-NODE-OUT`**. The first run had 692 of 919 tiles outside. The trace was disabled afterwards.

**Still holes (curator, 2026-10-28, same evening):** a thin tan band across the distant sea. That colour is sky
showing through a gap with no geometry at all. Neither Unified Water nor this DLL can add water where the terrain LOD
has no chunk. An offline check (`btr_water.py`, the cache against `XLODGen Output Terrain/meshes/terrain/Vyn/*.btr`)
found:

- Every `.btr` that exists has a water node.
- The terrain LOD stops at the **old** Vyn bounds: LOD4 x −69..58, y −55..124; LOD8 to y 128; LOD16 to y 136.
- **18 LOD4 chunks are missing although their LOD8 parent exists** (row y 125, x −69..−1; 207 sea cells). When the
  camera is close enough for that LOD8 chunk to split into its LOD4 children, a 4-cell strip has no terrain and no
  water.
- 6,067 Full Extend cells (west of x −69, south of y −55) have no terrain LOD at any level, so no distant water ever.

Likely fix: regenerate Vyn's terrain LOD (xLODGen) with `Zenderal - Vyn Full Extend.esp` loaded. That is the job
Full Extend does for Tamriel. Not yet confirmed that the curator's band is one of these strips: it needs the
player's position.

**The brown patches (trace 1.1.0 coverage + grid fix 1.0.2 log, 2026-10-28):** brown = LOD seabed where a cell has
no water tile; they vanish up close because finer chunks take over.
- Of 1,386 uncovered sea cells near the camera, 1,240 are in the Full Extend margin, which has no terrain LOD (nothing
  can draw there).
- The rest all lie in **LOD32 chunk −5,9**. It attached with `block->water` empty although its `.btr` (in
  `E - Meshes.bsa`, not xLODGen's output) has a `WATER` node.
- That file is the odd one of the 24 LOD32 files: no LODGen header, and an extra `background` node before `WATER`.
- Six inland LOD4/8 chunks also have no water node, correctly: they have no sea.

**1.1.0:** before Unified Water's hook runs, a block with no water pointer gets its chunk's child named `WATER`.
Unverified in game.

**Tiles drawn but not visible (trace 1.3.0–1.5.0, 2026-10-28):** the curator confirmed the seabed shows where whole
tiles vanish as the view changes. What the experiments showed:
- Forcing the tiles to draw (cull all pass, always draw, ignore multibounds) changed nothing.
- Setting each tile's plane flat at its own height changed nothing.
- Horizon Fix off changed nothing.
- A hook on `BSWaterShader::SetupGeometry` showed nearly every in-view tile set up every frame (e.g. 224/224).

So the tiles are submitted and still don't show.

**Bottled Shaders differs from upstream here.** Its own code (`InTheBottle/Bottled-Shaders` at `cfcac91ad`, the
installed build) runs `AddWater` under the water system's lock. It then pops the object and releases the
reflection/normals entries the object left behind (`RemoveOrphanedEntry`, deferred release `69180/70544`). Their
comment: those entries "keep raw pointers to its material". 1.1.0 copied upstream's older pop-only code, so every Vyn
tile left them behind. **1.3.0** copies Bottled Shaders' registration and helpers as they are. 1.2.0's 4-cell merge cap
is set back to 32 (off), so this is the only change. Unverified in game.

**Still unexplained (2026-10-28, late):** 1.3.0 didn't clear the patches. Trace 1.4–1.6, from a run where the F10 modes
showed on screen:
- All ~5,000 tiles carry flags `40C4`.
- Every property plane is flat at its tile's height.
- Properties are not shared between tiles.
- Mode 5 (plane forced), mode 6 (Depth bit `0x4` cleared) and mode 7 (Refractions bit `0x80` cleared) changed
  nothing. Caveat: the shader technique may be fixed when the render pass is built, so runtime flag edits may not
  reach the draw (unverified).

**LOD32 chunk −5,9 is Enderal's world-map mesh**, not terrain: `map` plane at z 100,000, `background` at 97,000.
1.1.0's by-name `WATER` hand-over was wrong and is removed in **1.3.1**; it hadn't fired in any later run.

**The seabed patches: fixed in 1.4.0 (verified in game 2026-10-28).** Every tile is now built with Unified Water's
flags minus bit `0x4` (Depth by the usual naming), set before the tile is first drawn.
- With Depth, whole tiles read about zero water thickness from the depth buffer. The shader then shows only its
  refraction, the seabed behind, which looks exactly like a missing tile and comes and goes with the view.
- *Why* the depth read fails for those tiles (Bottled Shaders' ReverseZ, DLSS upscaling, draw order) is not known.
- Cost: distant LOD water has no depth-based shallows. Loaded-cell water is unaffected.
- Trace 1.6's runtime flag edit (mode 6) did nothing, because the technique is fixed when the tile's passes are
  built. The flag has to be set at creation.
- 1.3.0's reflection/normals release (Bottled Shaders' own pattern) stays. The merge cap stays off (32).

**Near water flickered after 1.4.0 (curator's video, 2026-10-29):** jagged dark shapes changing every frame over the
clear shallow water near the player, i.e. two coplanar water surfaces fighting. Trace F11 dumps: all 19 LOD4 tiles over
loaded water cells were hidden as they should be. The drawn ones over those cells belonged to an attached **LOD16**
chunk whose quarter the LOD4 chunks had already taken over.
- The terrain quadtree keeps a coarse chunk attached for the quarters no finer chunk shows yet, and hides the others.
- Its water used to be a child of the terrain chunk and was hidden with it. Unified Water moves the water node under
  its own root, and its visibility hook (`UpdateWaterMeshSubVisibility`) returns early for anything but LOD4. So
  nothing hides a coarse chunk's water in quarters finer chunks cover. That's a Bottled Shaders bug too, not Vyn's alone.
- With the Depth flag (before 1.4.0) the extra tile was nearly invisible over real water, so the overlap didn't show.

**1.5.0:** tiles of chunks built here never cross a quarter of their chunk (`q = lod / 2`). The DLL keeps every attached
chunk (Attach hook, plus a new Detours hook on `BGSTerrainBlock::Detach` 30936/31739, chained after Unified Water's)
and, on every attach and detach, hides each LOD8+ tile whose quarter has a finer chunk attached. The log line `coarse
tiles hidden under finer chunks: N of M` shows it working. **Verified in game 2026-10-29** (curator: flicker gone; both
hooks reported ok, the hidden count changes as chunks attach).

Still to do: `Zenderal - Vyn Full Extend.esp` loads **before** `Occlusion.esp` (plugins.txt lines 438/444), against
its doc. Disable `Zenderal - Water Trace (testing)` after use. Worth reporting upstream: the grid origin
(`GetLODCoords`) and the Depth path on Unified Water tiles.

Rebuild against a Bottled Shaders update. The DLL refuses to hook if Attach no longer carries Unified Water's jump. It
depends on Unified Water's cache format and tile layout (`WaterCache.cpp`, `UnifiedWater.cpp`, dev branch 2026-10).

**1.5.1 (2026-11-09), for Bottled Shaders 1.0.27.** Source diff `f9a357c1` (1.0.22) → `15b72841` (1.0.27):
`WaterCache.cpp/.h` and the Attach/Detach hooks are unchanged, and `GetLODCoords` still assumes 0-aligned chunks, so
the DLL is still needed and still hooks. One change hit code copied here: Bottled now records the reflection/normals
array sizes before each tile's `AddWater` and **always** removes the entries that call created, even when another
thread holds a transient reference (before, `RefCount != 1` kept them listed, still pointing at the tile's material).
1.5.1 ports that line for line (`RemoveOrphanedEntry`'s `a_firstNew`); nothing else changed. **The live copy is in
*Zenderal - Patch Collection*** (`SKSE/Plugins/ZenUnifiedWaterGrid.dll`); the MO2 mod named above no longer exists.
1.5.0 kept in `E:/Zenderal-backups/2026-11-09-bottled-1.0.27-update/`. Unverified in game.

Upstream: worth reporting to Bottled Shaders. `GetLODCoords` (and `GenerateInstructions`' chunking) should use the
worldspace's LOD origin from its `.lod` file, not 0.

**1.5.2 (2026-11-10): the hook failed under 1.0.27.** Curator's report: the tan band across the distant sea was back
(Old Three River Watch). `ZenUnifiedWaterGrid.log` from the 2026-11-09 launch: `hooked BGSTerrainBlock::Attach and
Detach after Unified Water: FAILED`. So 1.5.1 never ran and Vyn's water was back on Unified Water's 0-aligned chunks.
- Bottled's hook code (`stl::detour_thunk`, `include/PCH.h`) is the same in 1.0.22 and 1.0.27.
- Both thunks' prologues are byte-identical (read through each build's PDB with dbghelp).
- The Detours error code was not logged, so the cause is still unknown.

1.5.2:
- hooks Attach and Detach in separate transactions;
- logs each site's first 8 bytes and the Detours error;
- **on failure, redirects Unified Water's own entry jump** (the `E9`/`FF 25` its Detours wrote at the game function)
  through an SKSE trampoline to ours, and calls the jump's old destination. That is the same chain (ours → Unified
  Water's → the game's), and none of Bottled's code is touched.

The log says which path was taken (`hooked with Detours` / `jump redirected`). Unverified in game.

**The plugin order had also slipped again** (2026-11-10): in both Ultra and *Ultra - Co-op (testing)*,
`DynDOLOD.esp` + `Occlusion.esp` loaded after `Zenderal - Vyn Full Extend.esp`. That is the 2026-10-31 slip, see
[`UnifiedWaterEnderal`](UnifiedWaterEnderal.md): Occlusion's Vyn bounds won.
