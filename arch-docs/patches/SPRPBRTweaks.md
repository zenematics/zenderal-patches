# SPRPBRTweaks

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** 8 generated PGPatcher JSONs (not committed)
- **Block:** none

SPR PBR's Duenenhaim (desert town) PBR parallax 1 → 0.3, and **off** for `loamwall01/02`: SRP's speckled height maps at PBR displacement made fur-like streaks on the Old Ishmorlep tower `0607D1` (Markarth dwarf tower mesh, ~14% of two shapes' area UV-stretched > 3×; 0.3 still streaked). Same-path JSON overrides; standalone MO2 mod that must **outrank** SPR PBR (below it in the left pane; it never did until 2026-11-06), PGPatcher rerun 2026-11-09 (applied). Generated. Unverified in game

- **Source:** `src/SPRPBRTweaks/` (generated: `tools/01-build-spr-pbr-tweaks.py`)
- **Ships:** *(no plugin — 8 generated PGPatcher JSONs, MO2 mod `Zenderal - SPR PBR Tweaks`, not committed)*
- **FormID block:** _(none)_

## What it does

Lowers PBR parallax on SPR PBR's (Enderal Nexus 1063) **Duenenhaim** (desert town) textures from
`displacement_scale` 1 to **0.3**: `loamwall01/02`, `sandplaster01`, `sandstone`, `sandstone01`,
`southbasewall`, `wrwoodplaster01`, `riftencanalwood01`.

**Why [verified 2026-10-24 from the user's video]:** after SPR PBR was installed and PGPatcher rerun, the Old
Ishmorlep tower `_00E_SandOldCityTower02 0607D1` (`SandOldCityTower02.nif`, PG Patcher Output's copy now on
`textures\pbr\...\duenenhaim\loamwall01`) showed fur-like streaks at grazing angles. SPR PBR's `loamwall01_p`
is SRP's 2022 height map unchanged: mostly flat bright with dark speckle, which full-strength PBR displacement
drags into hairs. Not known whether SRP's own (weaker, non-PBR) parallax showed it before.

Each JSON is SPR PBR's own, copied to the same `PBRNifPatcher/` path with only `displacement_scale` changed, so
SPR PBR's files are untouched and MO2's priority hands PGPatcher the override.

**v1.1 (2026-10-24, second video at 23:56): 0.3 was not enough on the tower, so `loamwall01/02` get PBR
parallax off** (`parallax` false, displacement 0; PBR roughness/normal kept). The tower is Skyrim's
Markarth dwarf tower (`MarkarthDwarfTower01City:*` shapes): measured per-triangle UV stretch shows shapes
`:56` and `:59` with ~14% of their area stretched more than 3× (median 1.2–1.8 elsewhere), plus mirrored UVs
on the top of the base block (the herringbone moss). Displacement on stretched UVs smears into streaks; the
stretch itself is SureAI's/Bethesda's mapping and stays.

## Load order

Must **outrank** `SPR PBR - Architecture Dungeons Misc`: directly **below** it in MO2's left pane (directly above it in
`modlist.txt`, whose top line wins), then rerun PGPatcher. `--scale S` changes the value (0 = flat PBR, no depth).
Rerun `tools/01` if SPR PBR updates.

## Status

Generated 2026-10-24. Unverified in game.

**It never applied until 2026-11-06.** "Sort above" was read as the left pane's above, so the mod sat at lower priority
than SPR PBR from the start (`modlist.txt` line 122 against SPR PBR's 35), and the 2026-11-03 merge moved the JSONs
into Patch Collection, which also loses to SPR PBR. PGPatcher always read SPR PBR's own values: PG Patcher Output's
Duenenhaim meshes (2026-10-30) carry full parallax. On 2026-11-06 the 8 JSONs went back into their own MO2 mod
`Zenderal - SPR PBR Tweaks`, directly over SPR PBR (Wabbajack `Include`), and out of Patch Collection 1.8.
PGPatcher was rerun on 2026-11-09 (01:18): the tower mesh `sandoldcitytower02.nif` now has `loamwall01` without a
`_p` slot and no PG Patcher Output mesh references `loamwall01/02_p` (parallax off applied); `sandstone01` keeps its
`_p` (0.3). Ships from list 0.9.5. Unverified in game.

## 62 incomplete PBR colour maps hidden (2026-10-26)

TexGen stopped with *File not found `textures/pbr/enderal/architecture/pyrean/dwemetaltiles03pyr_n.dds`*. SPR PBR
1.0.0 ships 62 `textures/PBR/**` colour maps with **no `_n`** and no `PBRNifPatcher` JSON (Ark `*icy`, all
`pyrean\dwe*`, Duenenhaim, Silvergrove and more). PGPatcher never uses them (none of the 711 `pbr\` texture bases in
PG Patcher Output's meshes matches one), but TexGen takes any `textures\pbr\<diffuse>` as a full PBR set, and it
has no setting to turn that off. `tools/02-hide-incomplete-pbr.py` renames each to `.dds.mohidden` inside
`SPR PBR - Architecture Dungeons Misc` (MO2 hides it), after backing it up to
`E:/Zenderal-backups/2026-10-26-spr-pbr-incomplete/`; it refuses if a PG Patcher mesh points at one. This is the one
edit to SPR PBR's own folder: no override can remove a file. **Rerun it after reinstalling or updating SPR PBR**,
before TexGen. Undo: strip the `.mohidden` suffix. TexGen not yet rerun.
