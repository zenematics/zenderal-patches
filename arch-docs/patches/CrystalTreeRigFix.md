# CrystalTreeRigFix

## Current summary

> Written in the former `CLAUDE.md` allocations row's form (2026-12-27 merge). Keep it current: it is the
> short version of this doc.

- **Ships:** Enderal 2.1's own `crystaltree03.nif`, MO2 mod `Zenderal - Crystal Tree Rig Fix` (not committed)
- **Block:** none

Arcane Tree `_00E_ArcaneTree04 0B35D8`'s trunk tore into flat slabs at the forks (curator 2026-12-09): Fixed Mesh Lighting (and ETATU Bark) ship Enderal **2.0's** mesh + FML's emissive fix, whose rig lets the wind drive four bones hung at one spot on the trunk; 2.1 re-rigged it to two and already has FML's emissive fix. The 2.1 file byte for byte, directly above FML in Ultra + co-op (Patch Collection ranks below FML); Wabbajack NoMatchInclude. FML's other 19 2.0-reverts carry its own geometry edits, left alone. Rerun `tools/01` after an Enderal or FML update. Generated. Unverified in game

- **Source:** `src/CrystalTreeRigFix/tools/01-restore-crystal-tree.py` (`--check` compares the deployed copy).
- **Ships:** Enderal 2.1's own `meshes\enderal\landscape\trees\nico\crystal trees\crystaltree03.nif`, byte for byte
  from `E - Meshes.bsa`, in its own MO2 mod **Zenderal - Crystal Tree Rig Fix** (not committed).
- **FormID block:** none (no plugin).

## The report

Curator's screenshots, 2026-12-09: an Arcane Tree (`_00E_ArcaneTree04 0B35D8`, ref `10B878`, model
`CrystalTree03.nif`) had its trunk torn into flat slabs at the forks.

## Cause

Two mods ship the mesh: **Enderal - Fixed Mesh Lighting** (MO2 priority above) and **ETATU - Bark Upscaled 2x**.
Both copies are **Enderal 2.0's** mesh: FML's differs from 2.0's in its eight `BSLightingShaderProperty` blocks only
(Emissive Multiple 0.25 → 0, plus the leaf emissive colour); ETATU's is FML's with its own `_n` normal paths.

Enderal 2.1 re-rigged the tree. Geometry, UVs and textures are unchanged, but:

| | 2.0 (FML, ETATU) | 2.1 |
|---|---|---|
| Bones the trunk/branch shapes are skinned to | `Bone002`, `Bone004`, `Bone006`, `Bone008` (+ `Trunk_Bone` on the scan shape) | `Bone002`, `Bone004` (+ `Trunk_Bone`) |
| BSTreeNode's second bone list (the bones the wind moves) | all four | `Bone002`, `Bone004` |

`Bone004`, `Bone006` and `Bone008` all hang at the same point on the trunk (684.8 units along it), so the 2.0 rig has
three wind-driven bones pulling the same part of the trunk in different directions. At the bind pose both rigs put
every vertex where the mesh has it (checked: the deviation is under 2 units), so the slabs only appear once the wind
moves the bones. That is why the geometry looks fine in a viewer and torn in game.

2.1 also merged FML's fix into this mesh: every lighting shader has Emissive Multiple 0 (and 2.1 clears `Own_Emit`
and SLSF2 bit 15 as well). So SureAI's 2.1 file is FML's fix **plus** the rig fix, and nothing of either mod is
lost by restoring it (ETATU's normal maps already lost to FML).

## The fix

The 2.1 file, unchanged, in its own MO2 mod directly above *Enderal - Fixed Mesh Lighting* in Ultra and co-op
(Patch Collection ranks below FML, so it can't carry it). Wabbajack NoMatchInclude rule added. The generator asserts:
`E - Update.bsa` ships no copy; both meshes have Emissive Multiple 0 everywhere; 2.1's wind moves fewer bones than
FML's; FML's copy = the 2.0 archive's mesh with only shader blocks changed (when the 2.0 backup in
`E:/Zenderal-backups/2026-10-19-pre-AE-migration` exists); and the winner in both profiles is FML or this mod.

Rerun `tools/01` after an Enderal or FML update.

## Other meshes FML reverts to 2.0 (not fixed)

Of FML's 596 meshes, 567 are byte-identical to 2.1's, 9 still fix an emissive 2.1 left at 1.0 (Goldenforst shrubs and
pines), and 20 differ from 2.1 though 2.1 has the same emissive values. Among those 20, only `crystaltree03` is
2.0 + shader edits alone. The scots pines `03`/`04` (+ Goldenforst), `kingstree03` and `whispertree01`-`07` also
carry FML's own `BSTriShape`/`NiNode` edits, so swapping in 2.1's copy would drop something FML changed; their
`_lod_flat` files are LOD only. Left as they are until one of them is seen broken in game.

Unverified in game.
