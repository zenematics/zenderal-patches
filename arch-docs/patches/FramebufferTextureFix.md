# Framebuffer Texture Fix

## Current summary

> Written in the former `CLAUDE.md` allocations row's form (2026-12-27 merge). Keep it current: it is the
> short version of this doc.

- **Ships:** `ZenFramebufferTextureFix.dll` (in Patch Collection)
- **Block:** none

The game's `kFRAMEBUFFER` render target has a null texture pointer in our list (RTV/SRV set), so Bottled Shaders' Night Eye and Camera FX (`CameraFX::GetSceneTarget` needs the RTV to view it) drew nothing: Night Eye active, screen unchanged. Twice a second sets the slot's texture to the RTV's resource (AddRef'd), logs it. Cause component not hunted (curator's call; ZenNightEyeTrace 1.3.0 holds an unrun write watch). Verified in game 2026-12-08 (one repair at load, Night Eye visible)

Ships `ZenFramebufferTextureFix.dll` (SKSE, 1.7.104 via Address Library). Source: `src/FramebufferTextureFix/`.
Live copy in Patch Collection.

## Problem

Night Eye was detected by Bottled Shaders (with [`NightEyeShaderFix`](NightEyeShaderFix.md)) but changed nothing on
screen (evLRise 2026-12-07, curator reproduced 2026-12-08). `ZenNightEyeTrace` 1.1.0 showed Bottled's Night Eye pass
running every frame with compiled shaders and no input; 1.2.0 showed why: the game's `kFRAMEBUFFER` render target
(`Renderer::GetRuntimeData().renderTargets[kFRAMEBUFFER]`) has its RTV and SRV but `texture` = null. Bottled
(`CameraFX::GetSceneTarget`, used by Night Eye and Camera FX) returns no target unless the RTV views that texture, so
both features silently did nothing. Bottled itself only rewrites the slot for HDR output (off in the list). Which list
component leaves it null was not hunted (curator's call: ship the fix); ZenNightEyeTrace 1.3.0 has a write watch on the
slot for that, unrun.

## Fix

From `kDataLoaded`, twice a second: if the slot's RTV views a resource and `texture` is not that resource, set
`texture` to it (AddRef'd, so the slot holds its own reference; the old pointer is never released) and log it
(`ZenFramebufferTextureFix.log`, first 50). Nothing else is touched; with a consistent slot it does nothing.

Verified in game 2026-12-08 through ZenNightEyeTrace 1.2.0's identical repair (one repair at load, held; Night Eye
visible). The shipped DLL verified in game the same night: one repair at load (`texture 0 -> ...`, 3360x1440 format 28), Night Eye visible, trace unticked. Camera FX now runs too: its screen effects may appear where
they did not before.
