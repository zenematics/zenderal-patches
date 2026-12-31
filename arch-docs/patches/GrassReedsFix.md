# GrassReedsFix

## Current summary

- **Ships:** one generated mesh, `meshes\landscape\grass\vurt_reeds.nif`, MO2 mod `Zenderal - Grass Reeds Fix` (not committed)
- **Block:** none (no plugin)
- **Source:** `src/GrassReedsFix/tools/01-build-grass-reeds.py` (`--check` compares the deployed copy)
- **Order:** must outrank *Skyrim Flora Overhaul stripped for Enderal* (Patch Collection ranks below it, so it can't carry this)

Enderal's grass reeds (`_00E_Grass_Reeds 03824E`) drew as a flat pale-grey, oversized silhouette. Built 2026-12-29;
ticked in Ultra, co-op and Grass Cache the same day;
**verified in game by the curator 2026-12-30**. Rerun `tools/01` after a Skyrim Flora Overhaul or Fixed Mesh Lighting update.

## The report

Curator, 2026-12-29, Old Dam Lookout pond (Vyn): "reeds are missing, they're just grey blobs". The console picked
`_00E_Reeds 037672` (ref `038254`), a TREE. That is a **different plant** standing behind, and it is fine.

How the real one was found:

- Num * (Bottled Shaders off; works only with Reverse Z off) made the grey shape vanish together with all grass, and
  showed the TREE reeds at their proper, much smaller size.
- The silhouette has oval heads, a side leaf and roots: `v_reeds.dds`, not `commonreed.dds`.

## Cause

Skyrim Flora Overhaul's mesh wins over Enderal's. Of the 56 GRAS models checked (4 more exist nowhere in the list) it is
the only one **without vertex colours** (vertex desc `0x1b00000650407`), which `RunGrass.hlsl` reads as `COLOR0`. Its
shape is also stored ~14x too big behind a 0.07 node scale; every other one sits at 1.0, bar one at 0.7. Both fit what was
seen, but neither was isolated in game, so the fix removes both.

## The fix

Fixed Mesh Lighting's copy (same vertex positions, white vertex colours) with the shape's transform baked into the
vertices. The generator asserts the shared geometry and that the result matches the bounds in `Zenderal - Grass Bounds`.

## Ruled out

Tree Instancing (toggled live), Reverse Z (off at launch), the TREE's mesh, textures and live materials.
