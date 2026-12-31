# MalphasBlessingUnderwear

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** generated meshes, MO2 mod `Zenderal - Malphas' Blessing Underwear` (not committed)
- **Block:** none

Zenderal is SFW: Malphas' Blessing's female skins (all but Dijaam's, 50 NPCs incl. Calia/Lishari) use a nude UNP body, so SureAI's `UnequipAll()` scenes (MQ11a camp, MQ10b corpse) showed them naked (report 2026-11-29). CBBE's own Bra/Panty fitted onto MB's surface (ray projection + cover pass, MB weights) and spliced into MB's unchanged mesh. Above MB - Fixes in Ultra + co-op; Wabbajack NoMatchInclude. Rerun `tools/01` after an MB/CBBE update. **Build 1 (2026-11-29 to 12-07) crashed the game whenever an MB woman's bare body loaded** (Bra/Panty shader type overwritten with 25, player crash 2026-12-07); build 2 deployed 12-07. Unverified in game

- **Source:** `src/MalphasBlessingUnderwear/` (generated: `tools/01-build-underwear.py`)
- **Ships:** MO2 mod `Zenderal - Malphas' Blessing Underwear`, two generated meshes
  (`meshes/MB/0bodies/F/FemaleBody_0.nif` / `_1.nif`), not committed: they are Malphas' Blessing's body with CBBE's
  underwear, built from the user's own install. No plugin. **Must outrank Malphas' Blessing (and MB - Fixes) in MO2**;
  enabled directly above `Malphas' Blessing - Fixes` in Ultra and Ultra - Co-op (testing). Wabbajack: `NoMatchInclude`
  in `Zenderal.compiler_settings`.
- **FormID block:** none
- **Status:** built, deployed and enabled 2026-11-29. **Build 1 crashed the game** (see below); build 2 deployed
  2026-12-07 (backup of build 1: `E:/Zenderal-backups/2026-12-07-mb-underwear-bad-shader-type`). Unverified in game.

## Why

Player report (Zesty Resty, 2026-11-29): "Calia fully in nude in *SFW* list". MQ11a, after the Kilean mercenaries:
choose to make a fire for Calia, the screen fades and she lies naked next to it. The same happens at Lishari's corpse
in the Dancing Nomad (MQ10b). Zenderal is SFW: no nudity anywhere.

- SureAI strip both on purpose: `_00E_MQ11a_Functions.FadeBackEverything` / `WakeUpPlayer` and
  `_00E_MQ11a_CaliaAliasScript`'s `Unconscious` state call `_00E_MC_CaliaREF.UnequipAll()`, and Lishari's corpse is
  re-dressed only by `SetOutfit`, which a dead actor does not show. In stock Enderal the bare body still wears
  underwear.
- **Malphas' Blessing gives its NPCs their own skins** (`WornArmor 0mbBody_*`, 50 NPCs, Calia `000831`, Lishari
  `00082E`). Every female one except Dijaam's uses `MB\0bodies\F\FemaleBody_0/1.nif`: one nude UNP shape
  (`SLIM PUSHUPNW3`, 6622 vertices), no underwear. The list's own body (CBBE, NeverNude option) has `Bra` + `Panty`
  shapes, and so does MB's male body and Dijaam's.
- Each MB skin addon sets its own skin texture set, laid out for that UNP mesh, so CBBE's body mesh cannot replace it.

## Fix

`tools/01` keeps MB's mesh byte for byte and splices CBBE's own `Bra` and `Panty` shapes (shader and textures
`FemaleUnderwear.dds` unchanged; texture-set overrides only touch skin shaders) into it with `nifse` (StingAndRise),
the Pathless Hand beard's skinned-splice pattern:

1. Each underwear vertex is placed on MB's surface: nearest CBBE body vertex, its normal offset and tangential rest,
   a ray from it along the normal to MB's surface (hits farther than 5 units fall back to MB's nearest vertex: the
   ray crossed to the other leg), offset kept (at least 0.12). The move is smoothed over the underwear mesh.
2. **Cover pass:** any MB body point under an underwear face (projection inside it, body-facing faces only) less than
   0.15 behind it pushes that face out; strap/hem side faces are skipped (pushing them sideways ran away 30 units).
   The first fit without it let MB's nipples and crotch through the CBBE-sized triangles.
3. Bone weights come from MB's nearest vertex, skin transforms from MB's body.

Asserts: MB's body read back unchanged, every underwear vertex ≥ 0.12 outside the skin, no skin point left in front
of the underwear, moves < 10 units. Checked by four-view renders (2026-11-29): fully covered on both weights; the
heavy weight's bra cups are a little boxy where they were pushed over MB's push-up bust.

## Build 1 crashed on load (2026-12-07)

A player (RTX 5080, Ryzen) crashed 2 minutes in with Calia Sakaresh's body loading on a background thread:
`VCRUNTIME140.dll+001C460` (`vmovdqu8 [rcx]`, a write to `0xC`) under `NiBinaryStream::binary_read` ←
Community Shaders' `BSLightingShaderProperty_LoadBinary` (`TruePBR.cpp:785`), stream
`meshes\MB\0bodies\F\femalebody_1.nif` = this mod's file.

- **Cause:** `splice()` wrote `add_string('')` to offset 0 of the new Bra/Panty `BSLightingShaderProperty`
  blocks, commented "shader name". In SSE that offset is the **Skyrim shader type**; the name is at offset 4
  (`nifse.LSP_CTRL` = 12 assumes exactly that). The string index, 25, became the type. There are 20 types (0-19):
  no material is made for 25, and the first material field read (the UV offset at material `+0xC`) is written
  through a null material.
- **Who hits it:** every NPC on an MB female skin (50, Calia and Lishari among them) whose torso is bare: SureAI's
  `UnequipAll()` scenes this mod was made for, corpses, and any outfit without a body piece. **Also the Phasmalism
  summon "Zar'Ah"** (`_38E_Phasmalist_Apparation_Warrior_Tier4 025312:FS`, a temporary `FF` copy per summon), whom
  Malphas Fixes Merge gives MB skin `000831`: a second player (Ryzen 7800X3D, RX 9070 XT, 2026-12-07 19:10) crashed
  three times fighting automatons in Agnod with her out (same stream, same type 25 at `RSP+218`). So every Phasmalist
  who summons her can crash.
- **Fix (build 2):** the type is CBBE's own for that shape (0, Default), the name -1 as CBBE's; the tool asserts
  both types against CBBE and MB and that every type is 0-19. Block diff against build 1: only the two types and
  one shape-name string index (one string fewer) changed; geometry identical.
- **Audit:** every `.nif` in the `Zenderal*` MO2 mods (1,173 SSE meshes, 4,472 lighting shader blocks) has a
  type in 0-19; no other generator writes to offset 0 of a lighting shader block.
- **Workaround for a player on build 1:** untick `Zenderal - Malphas' Blessing Underwear` until the list update.

## List-wide audit (2026-11-29)

Every winning `*body_0/1.nif` in the Ultra profile has underwear except CBBE's `femalebodyastrid`, which no Enderal
record uses. Not yet checked: creature/daedra bodies with other names (Apocalypse's `conjurationdaedric_body_*`,
`xivilaibody`).

## Regeneration

Rerun `tools/01` after a Malphas' Blessing or CBBE update (it reads both from `E:/Zenderal/mods`).
