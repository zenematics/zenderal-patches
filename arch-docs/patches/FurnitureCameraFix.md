# FurnitureCameraFix

## Current summary

- **Ships:** `ZenFurnitureCameraFix.dll`
- **Block:** none

Mining ore, sitting or climbing from first person no longer leaves the player stuck. CINEMACAM cancels Skyrim's furniture
camera, which strands a first-person player in first person. The plugin forces plain third person there and restores first
person afterwards. **1.1.0 (2026-12-29): live copy in Patch Collection; mining and sitting from first person work in
game.** **1.2.0 (2026-12-30): built, not deployed, not tested in game.** It holds the switch back to first person until
dialogue and scenes are over, and logs the camera state for the dirt mounds, **which this plugin does not fix** (they are
not furniture, see below). Ladders should be covered but are untested. 1.0.0 did not work.

**A second fix for the same bug exists on `feat/gadget-battery`** (ZenICSheatheFix 1.14.0): see *Overlap* below.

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

## Which reported cases it reaches (read 2026-12-30)

| Report | What it is | Covered |
|---|---|---|
| Mining | `PickaxeMining*Marker` furniture | yes, confirmed in game |
| Sitting | furniture | yes: log 2026-12-29 22:57-22:58, `NobleChair02RL 0C8DB9` twice and `NobleChair02R 0C674C` |
| Ladders | EVG Animated Traversal: all 15 climb, ledge, squeeze and vault markers are furniture with `FurnitureForce3rdPerson`, and its scripts never lock the controls **[verified in the records and scripts]** | should be, untested |
| Dirt mounds | **no furniture**: `_00E_TreasureMarkerScript` locks all controls, sets the player AI-driven, calls `Game.ForceThirdPerson()` and sends `IdleSmelterEnter` for 5 s **[verified in the source]** | **no**; cause of the hang not traced |

Related report, not this bug: "flickering Screen in crafting menus" (2026-12-08, the view zooms in and out behind every
crafting menu). It predates 0.9.9.9, which removed SmoothCam. ZenICSheatheFix's `HoldFrustumInMenus` cannot have acted
there: it needs a paused game, and CommonLib lists no pause flag for the Crafting Menu. In the 2026-12-29 trace the frustum
matches `worldFOV`, so the two-FOV fight SmoothCam caused is probably gone. **Check at a forge; nothing was changed for it.**

## Overlap with ZenICSheatheFix 1.14.0

`feat/gadget-battery` (not merged, no PR on 2026-12-30) patches `Cinemacam.dll+0x8F4EA` so that furniture used from first
person keeps Skyrim's furniture camera (state 5). Unverified in game by its own doc. By reading, both can be installed:
state 5 is not first person, so this plugin stays idle, except when the player switches to first person inside the
furniture. They look different: that one shows the furniture camera, this one plain third person, which Improved Camera
turns into its head camera. Its patch does not reach the dirt mounds either (its site handles the furniture camera).
Decide on one before both ship.

## What it does

Each `PlayerCharacter::Update` (vfunc `0xAD`), with sit state 1-3 and the camera in first person for 3 frames, it calls
`ForceThirdPerson`, and `ForceFirstPerson` once the player is out of the furniture. It checks again every 30 frames, for a
switch to first person inside the furniture. It does nothing while movement or look controls are off, in dialogue, in a
pausing menu, or on furniture with `FurnitureForce1stPerson 0A56D7`.

It is a separate DLL because the deployed ZenICSheatheFix is 1.13.2 while the repo's newest source is 1.12.1.

1.2.0: first person is only restored while the player is in control, so it no longer cuts into a dialogue or scene that
starts as the player gets up. `[trace]` lines record camera state, sit state and controls on every change while the player
is in furniture, or animation-driven with movement locked (at most 300 lines per launch).

After a CINEMACAM update, check whether it handles first person itself; then this plugin can go.

## Test 2026-12-29 (1.1.0)

Mining from first person works (curator). Log: forced to state 9 at 22:53:51.216, once, and it held for 16 s; Improved
Camera then ran its head camera (mode 2). The camera was back in first person at 22:54:07.165 without this plugin's
`first person restored` line, so something else switched it back first. Mining started in third person (22:54:16) needed no repair.

## Still to test

With 1.2.0, each from first person: climb a ladder, use a forge (also look for the flicker), and press the POV key while
mining. **Then dig a dirt mound (shovel needed) and keep the log:** its `[trace]` lines show whether the camera leaves
first person (0) and what it goes to. `ZenFurnitureCameraFix.log` (My Games\Skyrim Special Edition\SKSE) should have one `third person forced` line
per use, and `first person restored` if nothing else switched back first. Repeated `forced` lines mean something still undoes it.
