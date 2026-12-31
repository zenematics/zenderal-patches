# ZenNightEyeTrace → `ZenNightEyeTrace.dll`

## Current summary

> Written in the former `CLAUDE.md` allocations row's form (2026-12-27 merge). Keep it current: it is the
> short version of this doc.

- **Ships:** `ZenNightEyeTrace.dll`
- **Block:** none

**Testing tool, not part of the list** (Wabbajack-ignored). Logs Bottled Shaders 2.0.0's Night Eye state (enabled/active/pending, its effect list, its menu gates) next to the player's active Night Eye effects, once a second: Bottled said inactive while the player had `06B10C` (2026-12-08). Offsets for CommunityShaders.dll `0x6B14DE7B` only. **Untick after use**

**Testing tool, not part of the list** (MO2 mod `Zenderal - Night Eye Trace (testing)`, Wabbajack Ignore rule).
Source `src/ZenNightEyeTrace/`, build with `build.cmd`. Built 2026-12-08 for [`NightEyeShaderFix`](NightEyeShaderFix.md).

## Why

With `Zenderal - Night Eye Shader Fix.esp` loaded, the player carries `NightEyeEffect 06B10C` after casting Night Eye
(console `player.hasmagiceffect 6B10C` = 1, curator 2026-12-08), yet Bottled Shaders' Night Eye tab says
*Night Eye is inactive*. `NightEyeTransitionGlobal 0EFC75` is 0 in all 16 recent saves, so the spell's script is
not cancelling itself.

## What Bottled's check does (CommunityShaders.dll 2.0.0, TimeDateStamp `0x6B14DE7B`)

- The feature is a static object at RVA `0x26E0480` (vtable `0x157B6B8`). Per frame (`+0xC8DE30`), if enabled (`+0x50`)
  and none of Main Menu / Loading Menu / MapMenu / StatsMenu is open (state object `0x2775430`, bytes `+0x266..+0x269`,
  set from `UI::IsMenuOpen` at `+0xFDDEDB`), it queues an SKSE task every 0.1 s (pending byte `+0x142`).
- The task (`+0xC8E1F0`) needs the player in a cell and Main/Loading Menu closed, walks the player's active effects
  (game `VisitEffects`, ID 34540) with a visitor (`+0xC90F10`) that skips flags `0x48000` (inactive, dispelled) and
  matches the base MGEF against the list at `+0xF8` (filled with `06B10C` at data load) or archetype 14 (Night Eye),
  then writes the result to `+0x141`, which the menu shows.

## What it logs

Once a second on the main thread: the fields above, our own `IsMenuOpen` for the four menus, the list's FormIDs and
pointers, and every Night Eye effect on the player with its archetype, flags, time and base pointer. Unchanged lines
only every 10 s. Refuses to run on any other CommunityShaders.dll build. Log: `My Games/Skyrim Special Edition/SKSE/ZenNightEyeTrace.log`.
**Untick after use.**

## 1.1.0 (2026-12-08): the post pass's gates

Detection worked (active 1 during the effect) but the screen never changed, so 1.1.0 also logs, every second while
active, the fields `NightEye::DrawBeforeInterface` / `RenderPostProcess` (Bottled `dc8f82fef`) return on:
`activation` +0x170, `lastDrawnFrame` +0x17C, `worldPostProcessedFrame` +0x180, `worldPostProcessSeen` +0x184, vertex/pixel
shader +0x188/+0x190, `inputTexture` +0x198 (set only once `PrepareInput` had a scene target), `parameters` +0x1C8,
`inputFormat` +0x1FC, `reloadShaders` +0x200, `shaderCompileFailed` +0x201. Layout from `NightEye.h`, anchored on the
1.0.0 log: what 1.0.0 printed as a "timer" at +0x174/+0x178 is `elapsed` (climbs 1/s) and `queryElapsed` (cycles 0-0.1).
Reading: `lastDrawn` not moving = the draw is skipped before it starts (freeze gate: `seen` 1 with `worldPP` behind);
`lastDrawn` moving but `input` 0 = no scene target; `vs`/`ps` 0 or `compileFailed` 1 = the shader failed to compile.

### 1.1.0 result and 1.2.0 (2026-12-08)

1.1.0's log (curator, 22:25, Night Eye cast): `activation 1.000`, `lastDrawn` = `worldPP` advancing ~60 a second, `vs`/`ps`
true, `compileFailed 0`, but `input false` and `fmt 0` throughout, and no "Scene copy failed" in BottledShaders.log. So
`DrawBeforeInterface` runs every frame and `RenderPostProcess` returns at its input: `CameraFX::GetSceneTarget()` is
empty (no HDR, no D3D12 swap chain here, so that is `ViewsResource(kFRAMEBUFFER.RTV, kFRAMEBUFFER.texture)` failing)
or the target fails `PrepareInput`'s single-sample / non-array / TEXTURE2D check. Bottled's own Screenshot feature
(`ResolveSlotTexture`) allows for that slot's texture being null. 1.2.0 logs the slot (texture, RTV, the resource the
RTV views, their descriptions) whenever it changes, and as a test repair points a missing or wrong `texture` at the
RTV's resource (logged `REPAIRED`).

### 1.2.0 result and 1.3.0 (2026-12-08)

1.2.0 found `kFRAMEBUFFER.texture` = 0 while its RTV views a 3360x1440 format 28 (R8G8B8A8_UNORM) single-sample
texture (SRV set too); its repair set the texture once (one `REPAIRED` line, it held), `input` became true and the
curator saw Night Eye work. So the cause is the null slot texture, not Bottled's pass. Curator chose to find the mod
that leaves it null before shipping any repair. 1.3.0 turns the repair off (`kRepair`) and puts a hardware write watch
on the slot's `texture` and `RTV` (DR0/DR1, 8 bytes, every thread, re-set every 250 ms for 90 s then every 5 s, from
SKSE load): each writing instruction's first 3 writes are logged with before/after, module+RVA (Address Library ID in
SkyrimSE.exe) and the stack.
