# PBRLandscapeMeshMatch

## Current summary

- **Ships:** 8 generated PGPatcher JSONs (not committed)
- **Block:** none

Rock shelves, rock piles and dirt cliffs that SureAI hides in the ground wear the land's own texture set on one shape. *PBR and CM Landscapes of Vyn* makes the LAND PBR, but its PGPatcher rules match `landscape\...` while Enderal's copies are at `enderal\landscape\...`, so PGPatcher left those mesh shapes on the old texture plus ETATU's Complex Material mask: pale smooth sand patches on pebbly PBR sand all over Duneville (curator's screenshots 2027-01-02: `_00E_TropicalRockShelf01Beach01 06717C`, `_00E_TropicalRockShelf02Beach01 06717D`). One rule per texture, the source rule copied with the `enderal\` match and a `rename` to the PBR path: `tropicalbeach01/02`, `tropicalbeachgrass01`, `tropicalforestfloor02`, `dryrock01`, `desertdunes`, `desertdunes03`, `cobblestone02` (39 records use them in PG_1.esp). Own MO2 mod `Zenderal - PBR Landscape Mesh Match`, **created 2027-01-02, not ticked, PGPatcher not rerun, unseen in game**. Whether PGPatcher applies the `rename` rules as expected is unverified until that rerun. Needs a Wabbajack Include once kept.

- **Source:** `src/PBRLandscapeMeshMatch/` (generated: `tools/01-build-mesh-match.py`)
- **FormID block:** _(none)_

## Evidence

- `reference/base/Skyrim/Statics/_00E_TropicalRockShelf01Beach01 - 06717C`: shape `RockShelf01:0` -> TXST `067274` (`_00E_TropicalBeach01`, `Enderal\landscape\Tropical\TropicalBeach01.dds`), the set LTEX `06722C` uses.
- `PBR Landscapes of Vyn.esp` repoints `067274` to `pbr\landscape\Tropical\TropicalBeach01*` (land).
- `PG_1.esp` repoints the mesh shape to `PG_tropicalbeach01_00002A`: old diffuse + `tropicalbeach01_m.dds` + dynamic cubemap.
- The list of 8 came from scanning every PGPatcher texture set whose diffuse is `enderal\X` while a PBR rule exists for `X`. Left out: `enderal\medievalpack\wall4_noble` (SPR PBR, not landscape, not reported).

## Rerun rules

Rerun `tools/01` after a *PBR and CM Landscapes of Vyn* update, then PGPatcher.
