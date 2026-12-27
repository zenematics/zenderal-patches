# RemoveSmallRocksFix

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** 3 generated meshes, MO2 mod `Zenderal - Remove Small Rocks Fix` (not committed)
- **Block:** none

Small ground rocks drew solid black after Bottled Shaders 2.0: Remove Small Rocks hides them only by a fully transparent 4x4 texture, and BS 2.0's grass path skips the alpha test. Copies of the 3 rock-grass meshes with every triangle degenerate. Must outrank Remove Small Rocks; Wabbajack NoMatchInclude. Generated. Unverified in game

**Ships:** MO2 mod `Zenderal - Remove Small Rocks Fix`: 3 generated meshes (not committed), built by
`src/RemoveSmallRocksFix/tools/01-build-meshes.py`. Wabbajack `NoMatchInclude`.

## Problem (2026-12-07)

After Bottled Shaders went 1.0.27 → 2.0.x, the small rock pieces placed as grass (`landscape\grass\rockgrass01.nif`,
`rockgrasssnowobj01.nif`, `rockgrasswater01.nif`) showed as solid black chunks everywhere (curator, Castle Bleakstar).

Remove Small Rocks (Nexus 8733, v1.1 High Compatibility) never removes those meshes. It ships the vanilla meshes and points
them at `RocksGrass01.dds` etc., which it replaces with a 4x4 DXT1 texture whose every texel is the 1-bit transparent
colour (block `0000 ffff ffffffff`). The rocks were only invisible through the alpha test. Bottled Shaders 2.0's grass path
(Grass Optimizations' GPU instancing or TruePBR's new grass hook; not narrowed down) draws them without that test, so they
come out black.

## Fix

Copies of those three meshes in which every triangle is degenerate `(0,0,0)`. They keep the same blocks, the same counts and
the same file size, so nothing is drawn whatever the shader does. The tool asserts each shape's data size and reparses the output.
The MO2 mod must **outrank Remove Small Rocks** (it sits above it in the left pane). If Remove Small Rocks is ever removed,
remove this mod too. If not, the rocks stay gone.

Unverified in game.
