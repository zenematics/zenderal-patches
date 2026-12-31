# EnderalWaterfallMeshes

## Current summary

> Written in the former `CLAUDE.md` allocations row's form (2026-12-27 merge). Keep it current: it is the
> short version of this doc.

- **Ships:** 6 of Enderal's own meshes in Patch Collection (not committed)
- **Block:** none

White squares in a pool under a thin waterfall (player report 2026-12-09): Particle Patch replaces Enderal's `fxwaterfallthin*` with Skyrim's meshes, restoring the crossing sheet SureAI removed and whitening the base splash (`GradWhiteWaterSoft`, ENB [PARTICLE] tuning). Enderal's six files copied byte for byte from `E - Meshes.bsa`; the rest of Particle Patch stays. Rerun `tools/01` after a Particle Patch update. Location in the report unknown; unverified in game. **Not in effect since 2026-12-11** (files absent; Water for ENB outranks Particle Patch): see WaterfallMistEdgeFix

- **Source:** `src/EnderalWaterfallMeshes/tools/01-restore-thin-waterfalls.py` (`--check` compares the deployed copies).
- **Ships:** six of Enderal's own meshes, `meshes\effects\fxwaterfallthin{128x128,256x128,512x128,2048x128,2048x512,3096x256}.nif`,
  copied byte for byte from `E - Meshes.bsa` into **Zenderal - Patch Collection** (not committed).
- **FormID block:** none (no plugin).

## The report

Player report (Discord, 2026-12-09, "waterfall lighting bug"): under a thin waterfall falling from a stone arch, the pool
showed white squares and straight-edged white triangles where the splash meets the water. Default lighting settings.

## Cause (static evidence; the exact place in the screenshot is not identified)

SureAI ships its own versions of Skyrim's thin waterfalls in `E - Meshes.bsa`. Each is Skyrim's mesh **minus one
shape**: the second, crossing falls sheet (`Object02`/`03`/`04`, `fallsCrossMesh01`/`04`/`06`, 12 blocks with its
shader, alpha and controllers). Everything else, including the base splash particles `PCloud02`, is Skyrim's
(`FXfluidSub01.dds` through `GradWaterSpec`, emissive 0.75).

**Particle Patch** (busybobo, Nexus 65720, 1.4.4), a Skyrim mod, ships all of these paths. Its copies are Skyrim's
meshes, so in the list:

- the crossing sheet SureAI removed is back;
- the splash `PCloud02` is recoloured through `GradWhiteWaterSoft` (white) with emissive 0.8, and every layer gets
  SLSF2 `Uniform_Scale` (0x800) and lighting influence 255: tuned for ENB's [PARTICLE] lighting, which this list's
  Bottled Shaders (Effects 11) most likely does not apply (same finding as
  [`AncientRuinsWaterFix`](AncientRuinsWaterFix.md)'s white mist walls).

A white palette on the splash sprites shows the quad edges their dark `GradWaterSpec` palette hid: the likely squares.

Of the 12 waterfall meshes Enderal ships, these six are the ones where Enderal's copy differs from Skyrim's in its
shapes. `4096x256`, `512x64` and the two skirts have the same shaders as Skyrim's (blocks reordered only) and stay
Particle Patch's; the body meshes (`fxwaterfallbody*`) are not in Particle Patch and stay Enderal's.

## The fix

Enderal's six files, unchanged, in Patch Collection (MO2 priority 129, above Particle Patch at 995, in Ultra and
co-op). The generator asserts for each mesh that Skyrim's copy has exactly one shape Enderal's lacks, that
`E - Update.bsa` ships none, and that the winner in both profiles is Particle Patch or Patch Collection.
Particle Patch keeps every other mesh it ships. Patch Collection is already covered by Wabbajack's NoMatchInclude.

Rerun `tools/01` after a Particle Patch update, or if another mod starts shipping these paths (the assert names it).
If PGPatcher ever patches these paths, PG Patcher Output (priority 34) would win: add them to its blocklist.

## Status

Deployed 2026-12-09. **Unverified in game**: the reporter's waterfall location is not known, so the fix rests on the
mesh comparison above. If the squares remain, ask for the location (`prid` on the waterfall: its base model path),
and check the splash meshes (`fxsplash*`, `fxwaterfallmist*`), which Particle Patch also replaces.

**2026-12-11: not in effect.** None of the six files is in Patch Collection, and Water for ENB - Particle Waterfalls
(ticked again in Ultra) outranks Particle Patch for every one of these paths, so `tools/01` now stops on its winner
assert. While Water for ENB is ticked, [`WaterfallMistEdgeFix`](WaterfallMistEdgeFix.md) is the fix; this one only
applies to a profile without it.
