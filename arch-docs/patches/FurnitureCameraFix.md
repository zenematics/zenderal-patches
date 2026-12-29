# FurnitureCameraFix

## Current summary

- **Ships:** `ZenFurnitureCameraFix.dll`
- **Block:** none

Mining ore, sitting or climbing from first person no longer leaves the player stuck. When the player is in furniture
and the engine camera is still first person after 3 frames, it calls the engine's own furniture camera switch, or forces
third person if the engine refuses. **1.0.0 (2026-12-29): unverified in game, not deployed.**

- **Source:** `src/FurnitureCameraFix/` (C++ in `src/`, build with `build.cmd`, which finds Visual Studio by vswhere)
- **Ships:** **no plugin**: `SKSE/Plugins/ZenFurnitureCameraFix.dll`
- **FormID block:** none

## The reports

Discord `zenderal-bug-reports`: "Mining animation/camera bug" (2026-12-13; also dirt mounds, ladders, sitting; only from
first person; Immersive Interactions' *Unstuck Me* frees it) and "Get stuck when mining ore in first person"
(2026-12-29; also when switching to first person while mining). The curator reproduced it on 2026-12-29.

## What is known

- **The stuck state.** `ZenICSheatheFix.log`, 22:34:23.677: `cam=0 ... ic=Gathering(19) icMode=3 tp=1`. The engine camera
  is first person while the player mines, and Improved Camera is not in control. No later camera change was logged.
  **[verified]**
- **Improved Camera does not help here.** `CraftingState::OnEnter` forces third person when entered from first person
  (`+3BDC5`); `GatheringState` only asks for the third-person body, and `SetMode` returns 3 when the third-person camera
  is not zoomed to the head. **[verified by disassembly, 2.0.0.2326]**
- **The records are fine.** The `PickaxeMining*Marker` furniture has `FurnitureForce3rdPerson 0A56D8`, like the crafting
  stations. **[verified]**
- **The engine should switch.** `PlayerCamera::EnterFurniture` (ID 50813, `8F95B0` on 1.7.104) pushes the furniture camera
  (state 5) and keeps the old one for the way out. It returns early if state 5 is current or already in the return stack
  (ID 50812). `ExitFurniture` is ID 50814. **[verified by disassembly]**
- **No Furniture Camera** hooks the only call to it (`26F5E2`), and with Improved Camera loaded passes it on unless the
  camera is already third person. **[verified by disassembly]**

**Open: why the engine's switch does not happen or does not last.** State 5 never shows in the trace. The reports start
six days after ZenICSheatheFix 1.11.0 (2026-12-07) stopped Improved Camera forcing third person while the player is
animation-driven, which may have hidden this before. Not proven. This plugin repairs the state, whatever causes it.

## What it does

Each `PlayerCharacter::Update` (vfunc `0xAD`), with sit state 1-3 and the camera in first person for 3 frames:

1. Calls `EnterFurniture` (its first 13 bytes are checked at load). The engine then gives first person back itself.
2. If the camera is still first person, calls `ForceThirdPerson` and restores first person once the player is out.

It checks again every 30 frames, for a switch to first person inside the furniture. It does nothing while movement or look controls are
off, in dialogue, in a pausing menu, or on furniture with `FurnitureForce1stPerson 0A56D7`.

**Why not in ZenICSheatheFix:** the deployed DLL is 1.13.2, but the repo's newest source is 1.12.1. Building from it would
drop the 1.13 changes. It can move there once that source is committed.

## To test

Each from first person: mine ore, dig a dirt mound, sit, climb a ladder, use a crafting station. Then press the POV key
while mining. The view should go to third person and come back to first on leaving. `ZenFurnitureCameraFix.log`
(My Games\Skyrim Special Edition\SKSE) has a `Camera was still first person in furniture ...` line for each repair and
says whether the engine took the call; `engine refused` points to a stale furniture camera in the return stack.
