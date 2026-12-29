# FurnitureCameraFix

## Current summary

- **Ships:** `ZenFurnitureCameraFix.dll`
- **Block:** none

Mining ore, sitting or climbing from first person no longer leaves the player stuck. CINEMACAM cancels Skyrim's furniture
camera, which strands a first-person player in first person. The plugin forces plain third person there and restores first
person afterwards. **1.1.0 (2026-12-29): built, live copy in Patch Collection, mining from first
person confirmed in game.** Sitting, ladders and dirt mounds are untested. 1.0.0 did not work.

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
- **The engine does switch.** `PlayerCamera::EnterFurniture` (ID 50813, `8F95B0` on 1.7.104) pushes the furniture camera
  (state 5). **[verified by disassembly]**
- **CINEMACAM 3.0.2 undoes it. This is the cause.** `Cinemacam.log`, 22:49:43.288, as mining starts: "Skyrim's furniture
  camera is skipped, so your own camera stays in control". Its menu text says the same, and that it applies with its
  furniture shots off: there is no setting for it. **[verified: log and DLL strings]**
- **1.0.0 proved it.** It called `EnterFurniture` again: state 5 each time, back to first person one frame later, 8 of 8
  (22:49:43 to 22:49:48). **[verified]**
- **Crafting stations work** because the engine gives them plain third person (state 9), which stays. **[verified in the trace]**

## What it does

Each `PlayerCharacter::Update` (vfunc `0xAD`), with sit state 1-3 and the camera in first person for 3 frames, it calls
`ForceThirdPerson`, and `ForceFirstPerson` once the player is out of the furniture. It checks again every 30 frames, for a
switch to first person inside the furniture. It does nothing while movement or look controls are off, in dialogue, in a
pausing menu, or on furniture with `FurnitureForce1stPerson 0A56D7`.

It is a separate DLL because the deployed ZenICSheatheFix is 1.13.2 while the repo's newest source is 1.12.1.

After a CINEMACAM update, check whether it handles first person itself; then this plugin can go.

## Test 2026-12-29 (1.1.0)

Mining from first person works (curator). Log: forced to state 9 at 22:53:51.216, once, and it held for 16 s; Improved
Camera then ran its head camera (mode 2). The camera was back in first person at 22:54:07.165 without this plugin's
`first person restored` line, so something else switched it back first. Mining started in third person (22:54:16) needed no repair.

## Still to test

Each from first person: dig a dirt mound, sit, climb a ladder, use a crafting station. Then press the POV key
while mining. `ZenFurnitureCameraFix.log` (My Games\Skyrim Special Edition\SKSE) should have one `third person forced` line
per use, and `first person restored` if nothing else switched back first. Repeated `forced` lines mean something still undoes it.
