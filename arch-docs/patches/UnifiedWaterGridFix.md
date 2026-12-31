# UnifiedWaterGridFix

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `ZenUnifiedWaterGrid.dll`
- **Block:** none

Unified Water's chunk lookup assumes LOD grids start at multiples of the chunk size (Tamriel); Vyn's starts at −69, −55 (`vyn.lod`), so each chunk got another chunk's tiles: water popped with the camera and strips at LOD borders. Detours-chained after Unified Water's `BGSTerrainBlock::Attach` hook, rebuilds misaligned chunks' tiles from Unified Water's own cache on the real cells (registered like Bottled Shaders' own code). **1.4.0 builds the tiles without the Depth flag `0x4`**: with it, whole tiles read zero thickness and showed only the seabed (cause in Bottled Shaders unknown). **1.5.0 hides a coarse chunk's tiles in quarters a finer chunk covers** (Unified Water moves the water off the terrain node, so the game no longer does; they fought the real water near the player); tiles never cross a quarter; also hooks `BGSTerrainBlock::Detach`. **1.5.1** (2026-11-09) ports Bottled Shaders 1.0.27's tile-registration race fix; live copy in Patch Collection. **Under 1.0.27 the Detours commit FAILED (log), so 1.5.1 never ran; 1.5.2 (2026-11-10) falls back to redirecting Unified Water's entry jump through an SKSE trampoline — check `ZenUnifiedWaterGrid.log` says `ok` after every Bottled update.** **1.5.3 (2026-12-09): a finer chunk hides coarse tiles only once it has water of its own; a chunk the game attaches without a water node (LOD4 -17,-11) gets a node of ours** (the hole had shown the seabed as a flat sand square over the sea). 1.5.3 crashed in AddWater (plain NiNode, no multibound; and it built water for the LOD32 world-map mesh); **1.5.4** clones a game water node and skips LOD32; **1.5.5 acts on Vyn only** (from 1.5.2, the first build whose hook ran, it also rebuilt the meditation worldspace Akropolis, cells from -2,-1: its floating sheets were back); unverified. **1.6.0 (2026-12-26): the Akropolis sheets are Vyn's lake/river tiles left drawn after the worldspace change (no Akropolis chunk ever attaches; 1.5.5's guess was wrong): every water node the DLL built is hidden while another worldspace is current; `ZenUnifiedWaterGrid.ini` `[Tiles] Depth` (deployed 1 as a trial under Bottled 2.0.9, for the jagged distant shoreline; 0 = 1.4.0's flat tiles if seabed patches return)**; unverified. Needs Vyn Full Extend. Verified in game (1.5.1/1.5.2 unverified)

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

**1.5.3 (2026-12-09): a square of seabed in the sea.** The curator's recording (south-west coast, Bottled Shaders
2.0.9) showed a flat sand-coloured rectangle over the sea near the beach, coming and going with the camera. Log of the
same session: `attach without water node: LOD4 chunk at cell -17,-11`, right after the LOD8 chunk at -21,-15 was
rebuilt and `coarse tiles hidden under finer chunks: 13`. The game attaches some Vyn chunks with no water node, and
1.5.0's rule counted every attached finer chunk as cover, so the LOD8 tiles of that quarter were hidden with nothing in
their place: the hole showed the LOD seabed. (That chunk was also attached ~600 times in one minute at 11:37, cause
unknown.)
- A chunk counts as cover only once it has water of its own (tiles built, or no water cells in the cache).
- A chunk the game attached without a water node gets a plain `NiNode` of ours under Unified Water's root, holding its
  tiles (registered as usual, LOD4 tiles culled over loaded cells); it is removed on detach, on a re-attach the detach
  hook missed, and on a worldspace change. Logged once per chunk: `the game gave it no water node`.
- 1.5.2 kept in `E:/Zenderal-backups/2026-12-09-water-grid-1.5.2/`. Bottled 2.0.9's own registration dropped
  1.0.27's orphaned-entry cleanup (`Bottle-Compendium` branch); this DLL keeps it. Unverified in game.

**1.5.4 (2026-12-09): 1.5.3 crashed.** Crash 11:46:34 at `SkyrimSE.exe+052BEFF` (ID 32179, the game's
`TESWaterSystem::AddWater` under Bottled's thunk, `mov rbx, [rax+0x18]` on null), with the DLL's own frames under it.
The log's last line: `attach without water node: LOD32 chunk at cell -5,9`, which is Enderal's world-map mesh (1.3.1),
so 1.5.3 built water for the map. The real fault: `AddWater` reads the tile's parent as a `BSMultiBoundNode` with a
multibound, and 1.5.3's node was a plain `NiNode`. 1.5.4:
- never builds a node for LOD32;
- the node is a clone of another chunk's game-made water node (`CloneWaterNode`): its children dropped and its AABB
  moved onto the chunk's cells (world or node space, judged from the donor's box), logged `own water node from ...`;
- with no donor yet, it builds nothing and the coarse tiles stay shown (`cover` stays false).
Unverified in game.

**1.5.5 (2026-12-09): Vyn only.** The meditation worldspace `Akropolis` showed sand-coloured flat sheets floating
among the ruins again, gone when the player came close (curator's screenshot, "exactly like the unified water thing").
[`MeditationWaterFix`](MeditationWaterFix.md) still wins all 19 of its records (load-order scan of every active
plugin), so the data had not changed. What had changed: that fix was verified on 2026-11-09, **while this DLL's hook had
failed** (the 1.5.1 log above), and from 1.5.2 onward the hook ran. The DLL acted on every worldspace whose chunks are
not 0-aligned, and Akropolis (cells from −2, −1, no `.lod` file, no terrain LOD) is one, so it rebuilt Akropolis's
water tiles on a grid it was never built for. 1.5.5 tracks and rebuilds only Vyn's chunks and logs each other
worldspace once (`Akropolis: not Vyn, left to Unified Water`). The case rests on the dates, not a trace: no
Akropolis visit is in the current log. 1.5.4 kept in `E:/Zenderal-backups/2026-12-09-unified-water-grid-1.5.4/`.
Unverified in game.

**1.6.0 (2026-12-26): Vyn's water hidden outside Vyn; Depth switch.** Two curator reports the same day.

*Meditation sheets again* (recording 14:20, grey flat sheets at several heights among Akropolis's ruins). 1.5.5's
guess was wrong: the log of that session has no line at all while the player was there (not even `Akropolis: not Vyn`),
so no terrain chunk attaches in Akropolis and this DLL built nothing for it. What it shows instead: Akropolis's cells
sit on Vyn's cells -2..2, -1..2, and `Vyn_cache.wc` has lake and river tiles there at heights 500, 1280 and 2500 (cells
-3,0; -4..-1,1..3; 0..3,0..2). Vyn's water nodes stay under Unified Water's LOD water root when the worldspace changes
(no Detach reaches the hook), and Unified Water hides that root only in interiors (`UpdateWaterLODCull`). The match
with the hook's history still holds (sheets 11-07 and from 12-09 with the hook running, none on 11-09 with it failed);
why Unified Water's own wrongly-placed tiles did not show the same way is not known.
- `SyncWorldspace` (on every `TESCellFullyLoadedEvent`, main thread): each water node this DLL built is app-culled
  while another worldspace is current and shown again when its own is; `Rebuild` un-culls the node it fills.
- `CullCoveredQuarters` no longer erases other worldspaces' entries (it skips them), so the nodes can be shown again.
- `g_attached` is now under a mutex (hooks + sync).
- Log: `worldspace X: hid N water nodes of other worldspaces, showed M again (T tiles); LOD water root has R nodes, V
  visible with tiles`. In Akropolis V should be 0; if sheets remain with V > 0, the leftovers are not this DLL's nodes.
- **1.6.1 (2026-12-31): 1.6.0 removed all distant water in the Sun Temple.** Curator's screenshot from the temple: no
  sea, no rivers. Log: `worldspace CapitalCityUpperTemple: hid 70 water nodes of other worldspaces ... 0 visible with
  tiles`. `CapitalCityUpperTemple` (`07BBD0:Skyrim.esm`) is a child of Vyn with `UseLodData`, so Vyn's LOD is what it
  shows, and 1.6.0 compared the raw worldspace pointer. 1.6.1 compares through `LodWorld()`, which walks up
  `parentWorld` while `parentUseFlags` has `kUseLODData`. Akropolis has only `UseMapData`, so it still counts as a
  separate world. Same rule in `CullCoveredQuarters`. Any later per-worldspace test must use `LodWorld()`. Unverified
  in game.

*Jagged distant shoreline* (screenshots: stepped dark water edge along river banks and beaches, and a cell-shaped
border where the loaded cells' clear shallows end). That is 1.4.0's cost: tiles without the Depth flag are one flat
dark sheet cutting through the low-detail terrain LOD. The terrain LOD itself is dense (xLODGen LOD4 chunks ~490 KB).
- `SKSE/Plugins/ZenUnifiedWaterGrid.ini`, `[Tiles] Depth` (read once at data load; no ini = 0). `1` builds tiles with
  Unified Water's full `0b10000100`. **Deployed with `Depth=1` as a trial under Bottled Shaders 2.0.9**: if whole
  tiles show bare seabed again (the 1.0.22 fault), set it back to 0.
- 1.5.5 kept in `E:/Zenderal-backups/2026-12-26-unified-water-grid-1.5.5/`. Unverified in game.
- **2026-12-29: still blocky with `Depth=1`** (curator's screenshot; log confirms `Depth = 1`), so the flag is not the
  cause, and "the terrain LOD is dense" above missed the point. **Measured on the `.btr` files:** of 68,422 LOD4
  triangle edges that cross sea level, 61,630 have their underwater end below −400, and the commonest exact depth is
  **−550** (13,562 of a one-in-three sample); 17,647 of those edges are vertical. LOD8 is the same. That is xLODGen's
  *Optimize Unseen* (`TerrainWaterDeltaLOD4..32=23` in `Plugins.enderalseviewsettings` = the 550 entry, set for all
  four levels in the 2026-10-21 run): it moves every shallow underwater vertex 550 below the surface, so the shore is
  a cliff along the 128-unit vertex grid: stair steps, and no shallows for the depth fade. Fix = rerun xLODGen terrain
  **meshes** for Vyn with Optimize Unseen **off** for LOD4/8/16.
- **2026-12-31: `Depth=0` tried for one launch, changed nothing, back to `1`.** The curator reported hard-edged
  sheets on near water under mist (Old Ruin lake, Brownrock Cove cell −18, 2). They are **not** water tiles: the log
  confirmed `Depth = 0` and the sheets stayed; the console picks the mist ref on a sheet (`FXMistLow01LongHalfVis`
  `07776E`, refs `0313A1`/`0313A3`), and `disable` on it removes them. The mesh is the game's own
  (`Skyrim - Meshes0.bsa`, unreplaced) and sound: 3 horizontal sheets + a grid of vertical cards, every open edge
  at vertex alpha 0, unit normals, falloff 0.906→0.174, `Soft_Effect`. Also ruled out: True Storms' rolling fog
  (silencing it changed nothing; undone) and the card dipping under water. So the fault is in how Bottled
  Shaders' `Effect.hlsl` draws this card (it has its own `IS_VOLUMETRIC_FOG` case for exactly this permutation);
  which feature is **open**: needs a live feature toggle or a frame capture, not another static guess.
- **Done 2026-12-29** (curator's xLODGen run, meshes only, Vyn Full Extend loaded): 0 shore edges at −550 in the new
  files, underwater ends now at 0/−8/−16/−24; water node presence identical to the old file in all 1,904 shared
  chunks; the run also wrote the 96 LOD4 + 16 LOD8 chunks of rows y 125–133 the old meshes lacked (their textures
  already existed). Installed as MO2 mod **`XLODGen Output Terrain - Shoreline Fix`** (LOD4/8/16 `.btr` only, directly
  above `XLODGen Output Terrain`, which keeps the textures). The run's 24 LOD32 files are **not** installed: they have
  no textures and would replace Enderal's own LOD32. Not in any download archive yet, so the Wabbajack compile needs
  it handled. Unverified in game.
