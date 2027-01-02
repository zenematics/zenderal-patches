# ImprovedCameraSheatheFix

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `ZenICSheatheFix.dll` + ini
- **Block:** none

IC byte patches, gated per build: 1.1.2.4228's drawn-weapon camera drop NOPed; **2.0.0.2226 (1.2.0, 2026-11-08): `CAMERA::Manager::UpdateFOV` made hands-off in IC's ThirdPerson state** — it wrote the profile FOV over SmoothCam's offsets every frame (`[ImprovedCamera2] HandsOffFOVStates`, default ThirdPerson + Animation, more states without a rebuild; Debug=1 logs IC's own state); **1.5.0: IC acts only while the game's camera is really first person** — its camera states ask for "third-person body" through a Modifier byte (`manager+0x30`) and `SetMode` then takes the third-person camera and zooms it onto the head (mode 2: chairs, Immersive Interactions' *Force 3rd Person*, eating looked first person); `ThirdPersonBody=0` NOPs the Furniture/Animation entry zoom + force sites the head camera needs (chair verified in game; 1.5.2 dropped the `xor ebp,ebp` that also killed the scripted head camera after one frame). **1.5.4 `CameraFOV=0`: IC never writes `PlayerCamera::worldFOV`** — its first-person store wrote a lagging lerp every frame, hidden by the First Person FOV mod until the frame the camera left first person (chair / bite dropped 100 → 91; camera-FOV write watch); IC's FOV sliders are inert, the FOV mod owns first person, SmoothCam third. The base FOV outside first person was the **save game's** 90 (the engine saves `worldFOV`), so Settings' `FirstPersonFOV.ini` keeps the third-person override ON at 100. **1.5.5 `HoldSmoothCamInHeadCamera=1`**: SmoothCam's standing `fovOffset −15` applied to IC's head camera (a ThirdPersonState SmoothCam drives) read as a zoom from the eyes; the plugin holds SmoothCam's camera control (its API, as CCCStandDown does) exactly while IC's mode is 2 or its pending flag is up (1.5.6). **Verified in game 2026-11-08:** bench = vanilla furniture camera at FOV 100, bite = IC head camera at FOV 100 throughout. Shipped since the evening with `ThirdPersonBody=1` (curator's choice: IC's head camera on chairs and mounts too; 1.5.7 starts the SmoothCam hold on the actor's sit/sleep state — chair verified at FOV 100 from the first frame; a bite keeps SmoothCam's offset on its first frame only — 1.5.8's `PlayerCamera::Update` vtable hook is never called by the game, 1.5.9 is back on `PlayerCharacter::Update`). IC's transitions and Stabilization were tried for the chair jitter / eating height cut and reverted the same night: the curator rejects them as IC behaviour; final choice **vanilla chairs** (`ThirdPersonBody=0`), head camera for scripted animations only. 1.6.0 decides the SmoothCam hold in the late-frame `HUDMenu::AdvanceMovie` tick too (verified: no first-frame offset on a bite). The bite's remaining cut, measured with `[campos]`: one frame of the vanilla third-person camera (IC enters its ThirdPersonState a frame before it writes a position) + a ~10-unit forward jump (head camera = head anchor + (`Camera/Firstperson/forward` + 8) × body forward …, `Manager::BasePosition`); **1.7.0 `HoldCameraOnHeadCameraEntry=1`** holds the previous frame's camera root on that frame, and Zen.json's `Camera/Firstperson/forward = -10` (main + Combat) puts the head camera where the first-person camera was (`Body/Action/*` are body offsets, wrong lead). **Verified in game 2026-11-08 23:21 (5 bites):** held frame at the first-person transform, head camera then within 1.7 units of it. Left: the end of a bite cuts 4-11 units back (head leans forward; only an exit blend could hide it), and one bite fell to IC mode 3 (plain third person) for 0.6 s mid-animation (SetMode's zoom check; cause open). **1.8.0 (2026-11-09) `HeadCameraNearDistance=4`:** IC's `UpdateNearDistance` runs its first-person pitch rule in the head camera (near plane 15 looking level), which sliced the bread and the hand during a bite (recording); capped at 4 (IC's own minimum) while mode 2, plain first person untouched. Verified in game 2026-11-09. Found with a hardware write watch. **1.9.0 (2026-11-13) `[CreatureRace] ThirdPerson=1`: a player race without `ActorTypeNPC` (Prophecy's Centurion Armor ride) gets a vanilla third person** - forced third person each frame, IC's forced-third-person hook byte flipped for the ride, SmoothCam held (it anchors on `NPC Spine1`, which the Centurion skeleton lacks; the vanilla camera reads the skeleton's `Camera3rd`); first person back with the playable race. IC's first person had sat inside the mech (recording). Unverified. **1.10.0 (2026-12-05): Improved Camera 2.0.0.2326 supported as a third gated build** - IC was updated 2026-11-28 and 1.9.0 skipped every patch (third person at FOV 100 instead of SmoothCam's 85); sites re-found with the build's .pdb, one `Ic2Build` table per build, state enum has StatsMenu at 25 so `HandsOffFOVStates` runs to 35; **after any IC update read the log's first lines and port first**; **1.12.0 (2026-12-07): `ZeroFOVGuard` (a CCC handback left `worldFOV` 0 for a frame: zero frustum, white flash for seconds) and `HideBodyWhenNotInControl` (engine first person + IC mode 3 drew the body around the camera); 1.11.1 moved the debug trace onto PlayerCharacter::Update; unverified. **1.12.1**: the `Debug=1` write-watch byte dump crashed the game reading past a region (fixed: clamped to `VirtualQuery`); `[zoom]` trace for a 'third person further back' report (FOV is SmoothCam's 85: read `frustumW`, not `worldFOV`).** **1.13.0 (2026-12-08) `HoldFrustumInMenus=1`: a pausing menu in third person (list menus, message boxes) reset the camera's projection to the plain worldFOV 85 (frustumW 1.5155 -> 2.4054) while SmoothCam, which narrows it by its preset's offsets, does not run: the last unpaused frame's frustum is kept while paused; 1.13.2 detours the perspective setter ID 70643 itself (render passes re-set the plain FOV every paused frame: 1.13.0 did nothing, 1.13.1 blinked) and re-runs it with the FOV of the remembered width; `Debug=1` watches `frustum.right` (DR3); unverified.** **1.11.0 (2026-12-07): IC's `FirstPersonState::OnUpdate` forced third person + head zoom whenever the player was AI/animation-driven (IC action state 1, `IsAnimationDriven`): Enderal's prologue wake-up and Rocio's scene went headless third person (write watch on `PlayerCamera::currentState`, `Debug=1`); fifth ThirdPersonBody site `+0x368A8` jne -> jmp, first person kept; unverified in game** (`tools/icdump.py`, `tools/verify-sites.py`, steps in the doc). Unverified in game. A *scripted* forced third person (Eating Animations, Immersive Interactions' *Force 3rd Person*) is IC's hook + pending-flag path and keeps IC's head camera by default (1.5.1: `TakeOverForcedThirdPerson=1`, `IgnorePendingThirdPerson=0`), since the 1P arms have no idle animations; 0/1 make those a real third person. **1.14.0 (2026-12-26): Cinemacam 3.0's `KeepOwnCamera` threw the player out of the game's furniture camera back into first person (mining, mounds, ladders, chairs hung; player reports); found by signature and patched in memory for the from-first-person case (`[Cinemacam] FurnitureFromFirstPerson=1`); after a Cinemacam update read the log; unverified in game.** **1.15.0 (2026-12-30) `[HeadCameraWeapons]`: the wand (Hogwarts in Skyrim, keyword `000892:Dovapotter.esp`) and the attuned Arcane Bladestaff (`000B95` + global `000B97`, Prophecy) drawn in first person bring up Improved Camera's head camera (the engine's forced third person, as Eating Animations calls it; IC's hook answers with mode 2), so the MCO movesets' combos, charges and payload casts play; first person is restored on sheathe while the head camera is still up; `WeaponN=<hex>:<plugin>[;<hex>:<plugin> global > 0]`, up to 16; **1.15.1**: also when the camera enters first person with the weapon already out (a save loaded with it drawn: 1.15.0 only watched the draw); **1.15.2**: the request is the Papyrus `Game.ForceThirdPerson` (VM dispatch), the native IC's hook sits on: the engine call made a plain third person that was back in first person 8 ms later (1.15.2 VERIFIED 11:06: hook fired, head camera up, combos play); **1.16.0 `AttacksOnly=1` / `AttackGrace=1.0`**: the head camera only from the attack input (melee attack state leaving None) until a second after the last attack, sprinting and idling stay the plain first person (curator: "the 3rd person combos only happen when inputing attacks"; VERIFIED 11:24 recording: "looking pretty good"); **1.17.0 `ArmsRaise=0.35` / `ArmsDrop=30`**: on the return to first person the first-person model starts 30 units low and eases up into place (the idle "snapped into existence" - a one-frame cut in the recording); unverified.** Pairs with Settings' `FirstPersonFOV.ini` (3P override off), which counts only once First Person FOV and Tween Menu Fix sorts below Settings in MO2; sitting stays 1P while No Furniture Camera is ticked. Live copy in Patch Collection. Unverified in game

> Moved out of `CLAUDE.md` on 2026-10-13. Text is verbatim; `[verified]` marks and dates are as originally recorded.

- **Source:** `src/ImprovedCameraSheatheFix/`
- **Ships:** *(no plugin — `SKSE/Plugins/ZenICSheatheFix.dll` + `ZenICSheatheFix.ini`; the live copy is Patch Collection's)*
- **FormID block:** _(none)_

## What it does

**Every first-person sheathe ended with a small camera snap upwards, on all weapons.** Not an animation, setting or other mod (bisected in game 2026-10-11: OAR clips forced vanilla, IC-VanillaAnims off, head bob off, First Person Combat event off, First Person Overhaul off, Adjust Player Scale off, First Person Height Fix SKSE off — all still snapped; IC disabled — gone). Cause is hard-coded in Improved Camera SE 1.1.2.4228 `ImprovedCameraSE::TranslateCamera()` (ArranzCNL/ImprovedCameraSE-NG, source matches the shipped build): `upDisplacement = NPCEyeBone.local.z + HighHeelsOffset` (0 while sneaking) is zeroed `if (IsWeaponDrawn())`, so the camera drops by the eye-bone height while drawn and jumps back the frame the weapon state leaves Drawn/WantToSheathe/Sheathing. Head bob only changes how big it looks. Fix: SKSE plugin that on `kPostLoad` verifies 24 bytes at `ImprovedCameraSE.dll+0x78276` and NOPs the inlined `xorps xmm11,xmm11` at `+0x78282` (`0F 1F 40 00`) — the raise now always applies (the curator chose "always raised" over "never"). Other IC builds are logged and left alone; re-derive the RVA from IC's shipped `.pdb` with `dumpbin /disasm` (symbol `?TranslateCamera@ImprovedCameraSE@ImprovedCamera@@AEAAXXZ`) after any IC update. Log: `…\My Games\Skyrim Special Edition\SKSE\ZenICSheatheFix.log`. Also learned: `First Person Height Fix SKSE` duplicates IC's `bAdjustPlayerScale` (its author says not to run both) and was disabled in the same session. Built and deployed 2026-10-11, not yet verified in game.

## Status 2026-11-03: inert on Improved Camera 2.0 (superseded below)

The list moved to Improved Camera SE 2.0.0.2226 (Wabbajack CDN copy, `authored-files.wabbajack.org/ImprovedCameraSE-2.0.0.2226-RelWithDebInfo.zip_d9f12fc4-…`). The plugin's byte check fails there and it patches nothing (`ImprovedCameraSE.dll bytes at RVA 78276 do not match build 1.1.2.4228 - NOT patched`). The curator has seen no sheathe snap on 2.0 so far, so it is not being re-derived. Its DLL still ships in Patch Collection (harmless; it also logs camera state every few seconds); drop it at the next Patch Collection rebuild unless the snap returns.

## 2026-11-08: 1.2.0 — Improved Camera 2.0.0.2226 writes the third-person FOV

**Symptom (curator, 2026-11-08, right after IC went body-only):** third person "zoomed further out than the
SmoothCam preset intends"; first person zoomed in when eating (immersive eating animation) or sitting in a chair
during an Enderal cutscene. Not CINEMACAM (the curator ruled it out). Both are FOV writes, from two mods.

**Cause 1 — IC itself.** `CAMERA::Manager::UpdateFOV` (RVA `0x36700`; the build ships its `.pdb`, so
`dumpbin /DISASM:NOBYTES ImprovedCameraSE.dll` with the `.pdb` beside it is symbolized) runs every frame from
`Manager::Update`. It lerps `PlayerCamera::worldFOV` (`+0x13C`, `+0x158` on VR) toward the profile's FOV for IC's
**own** camera state (`manager+0x1B8`) with factor 1−exp(−6·dt) and writes the camera every frame. Only two states
take the hands-off path that writes the current FOV back unchanged (`0x36ACB`): Free (3) and Cinematic (0x1D);
TweenMenu (7) gets a write-through flag. ThirdPerson (9) lerps like the rest, so SmoothCam's FOV offsets (the active
`Zenderal - Settings/SKSE/Plugins/SmoothCam.json`: exploration −25, melee −25, vanity −25; the Apostate preset's
sitting −15, bow aim −15) are overwritten. A FOV table value ≤ 0 is not an off switch (the code then chases the
stale `+0x238` value). Trace (this plugin's Debug=1, 14:00 session): `cam=9 worldFOV=90..100`, the frustum
flickering between 90 and ~95 on alternate frames — IC's lerp against the FOV mod's 90 (cause 2).

IC's state enum (`CAMERA::CameraState::ToString` jump table, RVA `0x31F20`): 0 FirstPerson, 1 Vanity, 2 VATS,
3 Free, 4 IronSight, 5 Furniture, 6 Transition, 7 TweenMenu, 8 Animated, 9 ThirdPerson, 0xA Horse, 0xB Bleedout,
0xC Dragon, 0xD Animation, 0xE Crafting, 0xF Dead, 0x10 Dialogue, 0x11 DragonDismounting, 0x12 DragonMounting,
0x13 Gathering, 0x14 HorseDismounting, 0x15 HorseMounting, 0x16 MapMenu, 0x17 RaceMenu, 0x18 Spectator,
0x19 VampirelordTransition, 0x1A Vampirelord, 0x1B WerewolfTransition, 0x1C Werewolf, 0x1D Cinematic,
0x1E LichTransition, 0x1F Lich, 0x20 Sex, 0x21 SexTFC, 0x22 Unknown. `UpdateCameraState` derives it from the
vanilla camera state plus menus (a DialogueMenu without a BarterMenu is Dialogue, in first and third person alike);
`SetMode` returns 3 when IC is not in control (body disabled, MapMenu, RaceMenu).

**Fix (1.2.0).** On `kPostLoad`, if the 24 bytes at `ImprovedCameraSE.dll+0x367DC` read
`83 F8 03 0F 84 E6 02 00 00 83 F8 1D 0F 84 DD 02 00 00 F3 0F 10 83 64 02` (build 2.0.0.2226, TimeDateStamp
`0x6ADFE470`, md5 `75018b6c89d39f5343c0531283576758`), the 18-byte `cmp eax,3 / je / cmp eax,1Dh / je` pair becomes
a 14-byte absolute jump (+ 4 `int3`) into a VirtualAlloc'd stub: `cmp eax,<state> / je hands-off` for 3, 0x1D and
every state in `[ImprovedCamera2] HandsOffFOVStates` (default `9`), then `jmp 0x367EE` (normal path) or
`jmp 0x36ACB` (hands-off). Nothing else branches into the window (checked in the disassembly); neither continuation
consumes the flags; the stub's encoding was disassembled offline with capstone before deploying. The hands-off path
also resets IC's lerp value to the real FOV, so the lerp back to first person starts from SmoothCam's value, as the
vanilla 3P→1P FOV change does. The list is an ini so more states (Dialogue 0x10, Horse 0xA…) can be added without a
rebuild once the trace shows they occur while the player actually sees third person — IC's Furniture/Animation/
Crafting states are its first-person-with-body views and must keep the table, or SmoothCam's "sitting" value would
show inside them. On 1.1.2.4228 the old patches run as before; any other build is logged and left alone. `Mode=off`
disables everything. Debug=1 now also logs IC's own state / mode / target / lerp FOV
(`REX::Singleton<CAMERA::Manager>::GetSingleton` at RVA `0x2E9C0`; fields `+0x1B8`, `+0x1C0`, `+0x1A0`, `+0x23C`)
on every change.

**Cause 2 — First Person FOV and Tween Menu Fix SKSE outranks Zenderal - Settings.** `FirstPersonFOV.dll` hooks
the engine's first-person FOV (hands + world) and, with `bEnableThirdPersonFOVOverride`, the third-person FOV too;
its MenuZoomPatch blocks the kTween camera state (so IC's TweenMenu state never happens). Its own
`skse/plugins/FirstPersonFOV.ini` ships 100/100 and third person 90; Settings carries a 94/94 copy — but the mod is
at `modlist.txt` line 55 and Settings at 57 (top of the file = highest priority), so the mod's ini wins
(`FirstPersonFOV.log`: `Hands FOV: 100 … Third Person World FOV: 90`). Trace: plain first person `cam=0
worldFOV=100`; IC's Animation/Furniture states apply the profile's 94 → the "zoom in" on eating and cutscene chairs
appeared the day the profile went 100→94. Fix: Settings' `FirstPersonFOV.ini` gained `bEnableThirdPersonFOVOverride
= false` (+ `fThirdPersonWorldFOV = 94.0` and the `[Compatibility]` section) — **and the mod has to be dragged below
`Zenderal - Settings` in MO2's left pane** (MO2 was open, so modlist.txt was not edited). After both: plain first
person 94 (FOV mod), IC's states 94 (profile), third person SmoothCam alone.

**Status:** DLL built 2026-11-08 (`compiled/ZenICSheatheFix.dll`), the 24 bytes verified against the installed DLL
offline, deployed into Patch Collection with `Debug=1` for the first test. **Unverified in game.** Expected log:
`Patched ImprovedCameraSE.dll+367DC: UpdateFOV leaves the camera FOV alone in Free (3), Cinematic (29), ThirdPerson (9)`;
expected trace in third person: `cam=9 … ic=ThirdPerson(9)` with `worldFOV` at SmoothCam's value (69 in exploration
with the Apostate preset) and a steady `frustumW`. Re-derive every RVA after an Improved Camera update.

## 2026-11-08: 1.3.0 — IC 2.0 forces first person in its Animation state (Immersive Interactions, sitting) (not enough on its own, see 1.4.0)

**Symptom (curator, same day):** Immersive Interactions' MCM *Camera Mode: Force 3rd Person* had no effect, and
sitting stayed first person. **Cause:** `CAMERA::Manager::UpdateCameraState` turns IC's body action into its camera
state through a jump table (RVA `0x34404`) over IC's action enum — 0 None, 1 AI, 2 Animation, 3 Bathing, 4 BoatRide,
5 CartRide, 6 Craft, 7 Dialogue, 8 Fall, 9 Fish, 0xA Gather, 0xB Giantess, 0xC LichTransition, 0xD Parkour, 0xE Ride,
0xF Sex, 0x10 Sit, 0x11 Sleep, 0x12 Sneak, 0x13 Stagger, 0x14 Swim, 0x15 VampirelordTransition, 0x16 View,
0x17 WerewolfTransition (the profile's `Body/Action` list, alphabetical, with None in front) — and Animation,
Bathing, BoatRide, CartRide, Fish, **Sit**, **Sleep** and View all become the **Animation** camera state (0xD);
Craft → Crafting, Gather → Gathering, the transformations and Sex to their own states. For the Animation state
`CAMERA::Manager::SetMode` (RVA `0x34A30`) calls `PlayerCamera::ForceFirstPerson` whenever the camera is not first
person and IC's internal camera lock (`manager+0x18`; set only around the RaceMenu and the intro cart, console log
`<Camera Lock>`) is 0. Nothing in the profile gates it: `bEnableFakeFirstPerson` is General byte +2 (parser at RVA
`0xD2512`) and only *adds* forcing for the other third-person states; it is off in Zen.json. So Immersive
Interactions' `Game.ForceThirdPerson()` is undone within a frame, and a chair is first person even without No
Furniture Camera (which is also enabled, `modlist.txt` line 128, and keeps furniture first person on its own).

```
34B46  8B 43 38             mov eax,[rbx+38h]
34B49  83 F8 0D 0F 85 ..    cmp eax,0Dh ; jne 34BD6
34B52  83 7B 18 00 75 7E    cmp [rbx+18h],0 ; jne 34BD6
34B58  48 8B CE E8 ..       mov rcx,rsi ; call IsInFirstPerson (1216A0)
34B60  84 C0 75 08          test al,al ; jne 34B6C
34B64  48 8B CE E8 ..       mov rcx,rsi ; call ForceFirstPerson (121520)   <- 5-byte NOP
34B6C  C6 83 35 02 00 00 00 mov byte [rbx+235h],0
```

**Fix (1.3.0):** `[ImprovedCamera2] ForceFirstPersonAnimations=0` (default) verifies those 45 bytes and NOPs the
`call ForceFirstPerson` at `+0x34B67`. The branch still clears `[235h]` and returns IC's mode (CartRide ? 1 : 0),
so first-person animations are unchanged (the camera is already first person; `Update` runs the body block only for
modes 1/2) and a third-person one is left to whoever asked for it. `HandsOffFOVStates` now defaults to `9,13`: with
the force gone, a third-person animation would otherwise get IC's `fAnimation` lerped over SmoothCam's FOV; in first
person, hands-off means the FOV mod's value stays (no 100→94 zoom on eating even before the MO2 reorder). Open point
for the test: IC still believes it is in its Animation state while the camera is third person (mode 0) — body
anchoring/head hiding is expected to follow the real camera, unverified. Sitting goes third person only if No
Furniture Camera is also unticked (vanilla furniture camera); with it on, sitting stays first person by that mod's
design while Immersive Interactions' animations follow its MCM. Built and deployed into Patch Collection 2026-11-08
(Debug=1 kept). **Unverified in game.** Expected log line:
`Patched ImprovedCameraSE.dll+34B67: SetMode no longer forces first person in the Animation state (sit, sleep, scripted idles...)`.

## 2026-11-08: 1.4.0 — the 1.3.0 NOP changed nothing visible; the real switch is IC's ForceThirdPerson hook

**Test of 1.3.0 (curator, 20:05 launch):** both patches applied, yet sitting still looked first person. The
trace shows why: at 20:07:40 the vanilla camera went `cam=5` (Furniture) then `cam=9` (ThirdPerson) — the camera
*was* third person — with `ic=Animation(13) icMode=2`. Mode 2 is IC's head-camera view: it zooms the third-person
camera to −0.275 and positions it at the head, so it reads as first person. The `ForceFirstPerson` call 1.3.0
NOPed is only reached when IC's internal camera lock (`manager+0x18`) is 0, and in this flow it is 9.

**Mechanism.** `HOOK::MISC::ForceThirdPerson::func` (RVA `0xB3EB0`) is IC's hook on the engine's
`PlayerCamera::ForceThirdPerson` — the call behind Papyrus `Game.ForceThirdPerson()` (Immersive Interactions)
and the furniture camera switch. It runs the engine call, then, if `bEnableBody`, sets `manager+0x235 = 1`
("pending third-person body"); that flag is set nowhere else in the DLL. `SetMode` (`0x34A9F`) consumes it:
`[235h] = 0; [30h] = 1 (third-person body mode); zoom offsets = −0.275`, and `UpdateCameraState` (`0x33381`) locks
the state to ThirdPerson (9) while it is set, which is why SetMode's Animation branch was skipped. `SetMode` is
called from `CaptureCameraState` with `[30h]` as its argument and its result lands in `manager+0x40`, copied to
`+0x1C0` (what the trace logs as `icMode`). With `[30h]` set and the zoom at IC's −0.275 the third-person branch
returns 2. The POV key goes another way (`TogglePOV` sets `+0x261`) and stays a real third person — hence "IC only
hijacks forced third person".

**Fix (1.4.0), two single-site changes, both ini-gated and byte-verified:**

- `TakeOverForcedThirdPerson=0`: in the hook, `cmp byte [rcx],0 ; je +7` (skip the flag when the body is off)
  becomes `jmp +7` (`74 07` → `EB 07` at `+0xB3EDA`, 38 bytes from `+0xB3EC3` verified). The engine call still
  runs; IC just no longer flags it. A forced third person is then a plain third person to IC, like the POV key's.
- `ForceFirstPersonAnimations=0` now replaces `mov rcx,rsi ; call ForceFirstPerson` (8 bytes at `+0x34B64`) with
  `jmp 0x34CFB` (= `mov eax,3`, IC not in control) + a 3-byte nop: in the Animation state with the camera already
  third person IC steps aside; in first person the branch runs as before. 1.3.0's NOP had left IC in mode 0 on a
  third-person camera.

Expected after both: sit in a chair → the vanilla furniture camera (third person, SmoothCam's "sitting" offset)
unless No Furniture Camera keeps it first person; Immersive Interactions on *Force 3rd Person* → third person for
the animation, back to first person after if its *Return to 1st Person* is on; eating in first person → unchanged
(body shown). The trace now also logs `lock`, `tp` (`+0x30`) and `pend` (`+0x235`). Built and deployed into Patch
Collection 2026-11-08 (Debug=1 kept). **Unverified in game.** Expected log lines:
`Patched ImprovedCameraSE.dll+34B64: SetMode steps aside instead of forcing first person in the Animation state …`
and `Patched ImprovedCameraSE.dll+B3EDA: a forced third person (furniture, Game.ForceThirdPerson) stays a plain third person`.

## 2026-11-08: 1.4.0 tested — still the head camera; 1.4.1 instruments the path

**Test of 1.4.0 (20:19 launch, with the curator's recording):** all three patch lines logged, yet a bench still
gives IC's head camera (trace: `cam=5` then `cam=9`, `ic=Furniture(5)`→`Animation(13)`, `icMode=2`, `tp=1`,
`pend=0`, `lock=34`). Facts the trace settles: IC's internal lock (`+0x18`) idles at `0x22` ("Released"), never 0,
so SetMode's Animation branch (and 1.3.0/1.4.0's change to it) is dead code in practice. `tp` (`+0x30`) is written
only inside SetMode (whole-DLL scan, every width), and only its pending-flag block or the `bEnableFakeFirstPerson`
block can set it; the latter would force third person every frame in plain first person (lock ≠ 0), which does not
happen, and General byte +2 is only written by the profile parser (DetectMods writes a different struct at
`Plugin+0x118`). So the pending-flag block ran, i.e. `+0x235` was still raised although the only instruction that
writes it (`+0xB3EDC`) sits behind the `je` 1.4.0 turned into `jmp`. `pend=0` in the trace proves nothing: the flag
is set and consumed inside one frame, before the HUD tick that samples it. Also learned: the user's 14:08 rewrite of
Zen.json was their own save (FOV back to 100); the profile IC loads is the right file.

**1.4.1 (deployed 2026-11-08, unverified):** `IgnorePendingThirdPerson=1` (default) turns the `je` of SetMode's
`cmp byte [rbx+235h],0` (`74 3B` at `+0x34AA6`, 18 bytes from `+0x34A9F` verified) into `jmp`, so the block that
sets third-person body mode and the −0.275 zoom is skipped whoever raised the flag. With `Debug=1` the build also
installs two entry loggers (5/6-byte `jmp` to a stub allocated within 1 GB of the DLL that saves rcx/rdx/r8/r9,
calls the logger, restores, runs the displaced instructions and jumps back): one on IC's ForceThirdPerson hook
(`+0xB3EB0`, logs every call with the manager flags and the live byte at `+0xB3EDA`), one on SetMode
(`+0x34A30`, logs when `pend` is non-zero or `pend`/`tp` change). The first traced frame logs a read-back of every
patched site, the engine `ForceThirdPerson` entry (ID 50796) with the address IC's `mov rax,imm64 ; jmp rax` points
at, and the General bytes. Expected if the hook patch holds: `[IC hook]` lines with `pend=0` and `byte … = EB`;
if `pend=1` ever shows at `[SetMode in]`, something other than that hook raises it.

## 2026-11-08: 1.4.2 write watch names the real path; 1.5.0 fixes it

**1.4.1 proved the hook theory wrong.** Read-back: every patched byte in place, General = body on / fake first
person off; the engine's `ForceThirdPerson` (ID 50796) still starts with its original prologue, so IC's "replace"
hook is on something else, and the logger on IC's hook never fired while sitting. At the furniture frame SetMode was
entered with `tp` (`manager+0x30`) already 1 while `pend` was 0. Every static search for stores to `+0x30` found
only SetMode, so 1.4.2 armed a hardware write breakpoint (DR0/DR1 on `+0x30` / `+0x235`, ZenBoneTrace's mechanism)
with a vectored handler logging writer and stack.

**What the watch caught (20:48 launch, one bench):**

```
manager+30 0 -> 1  just before ImprovedCameraSE.dll+0x3824E  <- +0x34295 (UpdateCameraState, vcall [vtbl+18h]) <- +0x3258A (Manager::Update)
manager+30 1 -> 1  just before ImprovedCameraSE.dll+0x39699  <- +0x32A7F (SetCamera, vcall [vtbl+10h]) <- +0x34182 (UpdateCameraState)
manager+30 1 -> 1  just before ImprovedCameraSE.dll+0x3D0C5  <- +0x34295 ...   (every frame while seated)
```

`+0x3824E` is the `ret` after `mov byte ptr [r8+10h],1` in the folded `*State::OnUpdate(PlayerCamera*, Modifier&)`
shared by FurnitureState, DragonDismountingState and others (the symbol says DragonDismounting; identical code
folding); `+0x39699` is `FurnitureState::OnExit(Modifier&)` (`[rdx+10h] = 1` when the next action is Animation,
Sit or Sleep); `+0x3D0C5` is `AnimationState::OnUpdate` copying its own byte +8 (set in OnEnter) into `[r8+10h]`.
So: **the Manager embeds a `Modifier` at `+0x20`, byte `+0x10` of it (= `manager+0x30`) is "third-person body",
every IC camera state writes it from its OnUpdate/OnExit, CaptureCameraState hands it to SetMode as `r8b`
(`movzx ebp,r8b` at `+0x34A48`), and SetMode's third-person branch returns mode 2 once the state's OnEnter has
zoomed the ThirdPersonState to −0.275** (`FurnitureState::OnEnter` `+0x395FB`; `AnimationState::OnEnter` `+0x3CFD3`
for the cart ride and `+0x3D07C` after a `ForceThirdPerson` at `+0x3D077` when the vanilla camera was first person;
`+0x3CF71` forces third person for Bathing/CartRide/Dialogue/Fish/Swim/View). The pending flag `+0x235`, IC's hook
and the lock were a side path that never ran for a chair. The static scans missed the writes because the states
address the flag through the Modifier pointer (`[r8+10h]`, `[rdx+10h]`), not through the manager base.

**Fix (1.5.0), `ThirdPersonBody=0` (default):** five byte-verified edits — `movzx ebp,r8b` → `xor ebp,ebp ; nop`
(SetMode never honours the request: FirstPerson state keeps mode 0/1, every other state returns 3 = IC not in
control), and NOPs over FurnitureState::OnEnter's two zoom stores (14 bytes), AnimationState::OnEnter's bitmask
`ForceThirdPerson` (5), its cart-ride zoom (14) and its from-first-person `ForceThirdPerson` + zoom (19). Improved
Camera then acts only while the game's camera is really first person; a chair, a scripted third person, a mount
are the vanilla / SmoothCam camera. `HandsOffFOVStates` now defaults to every IC state but FirstPerson, for the same
reason. The earlier switches stay (harmless; `ForceFirstPersonAnimations` is dead code since the lock never reads 0,
`TakeOverForcedThirdPerson` / `IgnorePendingThirdPerson` cover a path furniture does not take). Debug=1 keeps the
entry loggers, the read-back (now also the five new sites) and the write watch. Deployed into Patch Collection
2026-11-08. **Unverified in game.** Expected: no `[watch] manager+30 0 -> 1` from the folded OnUpdate changing the
outcome — the byte may still flip, but `[SetMode in]` must show `mode40=3` on furniture and the camera must stay
`cam=5`/`cam=9` at the game's own distance. Sitting goes third person only if No Furniture Camera is also unticked.

## 2026-11-08: 1.5.0 verified for furniture; 1.5.1 splits scripted third person from furniture

**1.5.0 test (20:57 launch):** a bench is the vanilla furniture camera now — `cam=5` for the whole sit,
`ic=Furniture`→`Animation`, `icMode=3`, `tp=1` ignored. Eating, though, went to a plain third person: Eating
Animations and Sounds SE calls `Game.ForceThirdPerson()` when you eat in first person (its one-hand/two-hand
scripts carry `ForceThirdPerson` / `ForceFirstPerson` / `i1stPerson`; the MCM has no camera option, only chair and
table settings), and the trace shows IC's hook firing once per bite (`[IC hook] ForceThirdPerson #1..#3`, pending
flag suppressed by 1.4.0) followed by `cam=9 ic=ThirdPerson icMode=3`. So IC's hook *is* installed, on the Papyrus
side of `ForceThirdPerson`, not on the engine function the 1.4.1 read-back probed — that read-back was looking at
the wrong address, and the 1.4.0 patch did work for scripted calls. Furniture never goes through the hook.

**The curator wants both:** a chair → real third person; a first-person animation (eating) → first-person look with
no zoom. IC's head camera (mode 2) is the only way to watch an idle from the eyes: the first-person arms have no
eating/idle animations, the body does. Immersive Interactions' own MCM text says the same ("If you want animations
in 1st person … Immersive First Person View or Improved Camera").

**1.5.1:** `TakeOverForcedThirdPerson` defaults to 1 and `IgnorePendingThirdPerson` to 0 again, so a *scripted*
forced third person (eating, Immersive Interactions on *Force 3rd Person*, any `Game.ForceThirdPerson`) becomes
IC's head camera as IC designed it, while `ThirdPersonBody=0` keeps furniture, beds and mounts on the vanilla /
SmoothCam camera (the two paths are separate: hook + pending flag vs the states' Modifier byte; SetMode's pending
block sets `bpl` itself after the `xor ebp,ebp`, so the two switches compose). Consequence to know: IC cannot tell
Eating Animations' forced third person from Immersive Interactions', so with these defaults II's *Force 3rd Person*
also shows as the head camera; set `TakeOverForcedThirdPerson=0` + `IgnorePendingThirdPerson=1` to get a real third
person for both instead.

**The zoom in that head camera** is the First Person FOV mod's third-person override (90) applying because the
camera is technically `kThirdPerson` (trace: `fov=90` whenever `cam=9`), not anything IC does (IC's FOV table is
hands-off outside its FirstPerson state since 1.5.0). Settings' `FirstPersonFOV.ini` already turns that override off;
it only counts once *First Person FOV and Tween Menu Fix SKSE* is dragged below *Zenderal - Settings* in MO2 (still
above it at `modlist.txt` 57 vs 59; MO2 was open at every point today, so not edited here). Also seen: in the
vanilla furniture camera nothing writes the FOV, so it keeps IC's last FirstPerson-state lerp value (~91–93 instead
of 100); with the FOV mod reordered the furniture camera will be whatever that mod leaves - another reason to keep
its third-person override off. 1.5.1 deployed into Patch Collection (Debug=1 kept). **Eating with the head camera
unverified in game**; furniture verified.

## 2026-11-08: 1.5.1 tested; 1.5.2 — the request stays, the queued FOV goes

**Goal, in the curator's words:** IC must not change FOV / zoom in when any interaction is happening. Chairs third
person, eating first-person-looking, nothing moves the FOV.

**1.5.1 test (21:26 launch):** the FOV mod now loads Settings' ini (100/100, third-person override off — the MO2
reorder worked). A bench is the vanilla furniture camera (`cam=5`, `icMode=3`). Eating: IC's hook fired, the
pending block set `tp=1`, zoom −0.275, `icMode=2` — for **one frame**; the next frame `icMode=3` with `tp=1` still
set. Cause: 1.5.0's `xor ebp,ebp` at SetMode's entry discarded the persisted request on every later frame, so the
head camera could never last. The furniture camera also sat at 90.95 → 95.5 (one lerp step higher per sit) instead
of 100: UpdateFOV's hands-off path applies the FOV that TransitionCameraState queues in `manager+0x264` once per
state change (`movaps xmm6,xmm1` at `+0x36ADD`), and that queue carries IC's stale FirstPerson-state lerp.

**1.5.2:** the `xor ebp,ebp` site is dropped (SetMode honours the request again). That is enough for furniture
because the head camera also needs the −0.275 zoom, which only the four NOPed entry handlers and the pending block
write: a chair's request now hits the zoom check (`comiss -0.275,[tps+74h]`) with a vanilla zoom and returns 3,
while a scripted forced third person zooms itself in the pending block and keeps mode 2 as long as `tp` stays 1
(it is cleared when the camera returns to first person with a non-animation action, `+0x34C28`). The queued-FOV
`movaps` becomes a 3-byte nop (34 bytes from `+0x36ACB` verified), so the hands-off path writes the camera's own
FOV back and nothing else; with the FOV mod writing last in first person, a chair or the head camera inherits 100.
`ThirdPersonBody=0` now means only the four entry-handler NOPs. Deployed into Patch Collection 2026-11-08
(Debug=1 kept). **Unverified in game.** Expected: eating → `icMode=2` for the whole animation, `fov=100`
throughout; chair → `cam=5 icMode=3 fov=100`.

## 2026-11-08: 1.5.3 watches the camera FOV; 1.5.4 — Improved Camera never writes it

**1.5.2 test (21:48):** eating keeps the head camera for the whole animation now, but its FOV drops 100 → 94.53 on
the first frame; a chair drops to 93.30. Both are IC's own stale FirstPerson-state lerp (`icLerp` of the previous
first-person stint). Inside IC only UpdateFOV's two stores write `PlayerCamera::worldFOV` (the others are
SexTFCState::OnEnter and the console command), both offset terms of the hands-off path are zero here (`+0x244` is
only ever cleared, `+0x240` is the free camera's mouse-wheel step, `+0x264` is queued only by the free camera,
SexTFC and DialogueState::OnExit), so the hands-off path echoes what it reads — the writer was not visible
statically.

**1.5.3 (instrumentation only):** the write watch moved to `PlayerCamera::worldFOV` (DR0, 4 bytes) and
`manager+0x264` (DR1), ignoring writes that leave the value unchanged, IC's first-person store (`+0x368FB`) and
anything from `FirstPersonFOV.dll`. **Result (21:58 launch):** one hit at load (`memcpy` from `SkyrimSE.exe`
restoring the save's 90), then nothing during a bench (100 → 90.96) or a bite (100 → 91.82). The drop therefore
comes from one of the two writers the watch skipped, and the FOV mod only ever writes 100: **IC's first-person-state
store writes its lagging lerp into the camera every first-person frame, the FOV mod overwrites it a moment later,
and on the frame the camera leaves first person nothing follows, so the stale value sticks.** (Why the lerp lags
the 100 target by 5–9 degrees and advances one step per state cycle was not pursued; it is IC's internal business.)

**1.5.4, `CameraFOV=0` (default):** both `movss dword ptr [rdi+rbp],xmm6` stores (`+0x368FB` normal path,
`+0x36B63` hands-off; 16 bytes of context each verified) become 5-byte NOPs. Improved Camera no longer writes the
camera FOV at all: first person is the First Person FOV mod's (100 in Settings' ini), third person SmoothCam's, a
chair or the head camera keep whatever the last first-person frame left (100). IC's FOV sliders are inert with
this on; its hands-FOV modifier write (`fWorldFOVModifier`, 100 = the FOV mod's hands value) is untouched.
Deployed into Patch Collection 2026-11-08 (Debug=1 kept, the FOV watch still armed). **Unverified in game.**
Expected: `fov=100` in every `[cam]` line after the load, no `[watch] worldFOV` hit from IC.

## 2026-11-08: 1.5.4 tested; the base FOV was the save game's; 1.5.5 holds SmoothCam during the head camera

**1.5.4 test (22:02):** IC's camera-FOV stores gone (`[verify]` NOPs in place), and the FOV outside first person is
now a flat **90.00** everywhere (bench, bite) instead of IC's lerp — with no writer caught by the camera-FOV watch
except one at load: `memcpy` from `SkyrimSE.exe+0x637E95` restoring **90 from the save game** (94 from
`Enderal.ini` until then). The engine saves `PlayerCamera::worldFOV`; the save carried the FOV mod's old
third-person override (90). In first person the FOV mod writes 100 every frame; nothing wrote the non-first-person
value, so it stayed at the save's 90. **Fix:** Settings' `FirstPersonFOV.ini` turns the third-person override
back **on, at 100** — the same base in every camera state, written each frame, so the save stops mattering.
SmoothCam's preset offsets ride on top of that base (it adjusts the frustum, not `worldFOV`: the watch never saw
it), so the earlier worry that the override "fights SmoothCam" was wrong; the 90 value was the problem.

**The remaining narrowing is SmoothCam on IC's head camera.** During the bite the frustum read 75° equivalent
(`frustumW=2.0142`) against a `worldFOV` of 90: SmoothCam's `standing.fovOffset = −15` (the active preset: −15 in
every movement state, −25 in melee), applied to the ThirdPersonState that IC's head camera (mode 2) is riding.
Without IC a forced third person is a normal distant third-person view, so the same offset is just framing — the
curator's "it only happens with IC" is exactly right. IC is a SmoothCam API consumer (`Added API consumer
'ImprovedCameraSE'`) but never takes the camera for its head view, so SmoothCam keeps driving (and offsetting) it.

**1.5.5, `HoldSmoothCamInHeadCamera=1` (default):** the plugin registers for SmoothCam's interface (V2, the one
CCCStandDown proved on this list), hooks `PlayerCharacter::Update` (vfunc 0xAD, main thread) and, whenever IC's
mode (`manager+0x1C0`) is 2, calls `RequestCameraControl`; the frame the mode changes it calls
`ReleaseCameraControl`. With control held SmoothCam does nothing to the camera (API contract: "you get the camera
as-is"), so the head camera keeps the FOV mod's 100 and IC's own positioning. `AlreadyTaken` is logged once and
left alone. Deployed into Patch Collection 2026-11-08 (Debug=1 kept). **Unverified in game.** Expected: during a
bite `[cam]` shows `icMode=2`, `fov=100.00`, `frustumW=3.1284`, and the log has `Holding SmoothCam's camera …` /
`Released SmoothCam's camera …` around it; a bench stays `cam=5 fov=100`.

## 2026-11-08: 1.5.5 verified; 1.5.6 holds one frame earlier

**1.5.5 test (22:12 launch):** `SmoothCam interface obtained (V2)`; the FOV mod loads the third-person override at
100. A bench: `cam=5` the whole sit, `icMode=3`, `fov=100.00`, `frustumW=3.1284` (= 100) throughout — **the vanilla
furniture camera with no FOV change, verified.** Two bites: `Holding SmoothCam's camera …` the frame IC's pending
block fires, `icMode=2` for the whole 4.5 s animation, `fov=100.00`, `frustumW=3.1284`, `Released … (result 0)` the
frame the mode drops — **IC's first-person-look head camera at the game's FOV, verified**, with one exception: a
single frame at the start of each bite showed `frustumW=2.4054` (SmoothCam's −15 landing once), because the
`PlayerCharacter::Update` hook sees IC's mode 2 one frame after the camera update sets it.

**1.5.6:** the hold also triggers on IC's pending flag (`manager+0x235`), which IC's ForceThirdPerson hook raises
earlier in that same frame, so SmoothCam is held before its update runs. Deployed into Patch Collection 2026-11-08
(Debug=1 kept). The one-frame blip is unverified fixed; everything else above is verified.

**Where the switches stand (Patch Collection ini):** `CameraFOV=0` (IC never writes the camera FOV),
`HandsOffFOVStates` = all but FirstPerson, `ThirdPersonBody=0` (chairs / beds / mounts = vanilla camera; set 1 for
IC's head camera on furniture — with the two fixes above that is the first-person look at the game's FOV),
`TakeOverForcedThirdPerson=1` + `IgnorePendingThirdPerson=0` (scripted forced third person = IC's head camera),
`HoldSmoothCamInHeadCamera=1`, `ForceFirstPersonAnimations=0` (dead code, lock never 0). Settings'
`FirstPersonFOV.ini`: 100/100, third-person override ON at 100 (the save game carries `worldFOV`; the override
makes the save irrelevant). The FOV mod sorts directly below *Zenderal - Settings* since 21:08.

## 2026-11-08 evening: the curator chose the head camera on chairs too (1.5.7)

With eating verified as IC's head camera at the game's FOV, the curator asked for the same on chairs instead of the
vanilla third person they had picked in the morning. That is `ThirdPersonBody=1` (IC's furniture / mount takeover
left alone; the four entry-handler NOPs are not applied), now the shipped value in both the repo ini and Patch
Collection's. One addition for it: furniture raises no pending flag, so the SmoothCam hold would have started a
frame after IC's mode became 2 and SmoothCam's offset would land once per sit, as it did on bites before 1.5.6. The
actor's sit/sleep state (`ActorState::GetSitSleepState() != kNormal`, which also covers mounting) changes before the
camera does, so with `ThirdPersonBody=1` the hold also starts on it. Deployed 2026-11-08 ~22:30 (Debug=1 still on).
**Unverified:** chair → IC head camera at FOV 100 with no first-frame blip. Set `ThirdPersonBody=0` to go back to
the vanilla furniture camera (verified earlier today).

## 2026-11-08 late: chairs verified on the head camera; jitter and the eating cut are IC settings; 1.5.8

**1.5.7 test (22:21 launch):** a chair now gives IC's head camera at FOV 100 with no first-frame offset — the hold
starts on the sit state, before the camera changes (`Holding …` logged with the Furniture SetMode entry). The save
now carries 100 (`[watch] worldFOV 94 -> 100` at load). Bites still showed SmoothCam's offset for one frame
(`frustumW=2.4054` at the mode-2 frame), which pins the frame order: PlayerCharacter::Update, where the hold was
decided, runs **after** the camera update, and IC's ForceThirdPerson hook raises the pending flag on a Papyrus
thread (`[IC hook]` lines carry a non-main tid), where SmoothCam refuses requests. A seated stretch at `icMode=3`
(22:23:30–37) followed a scroll-out: IC's own "zoom out of the head camera into third person" on furniture.

**Curator's two new reports, both IC settings this morning's body-only profile had turned off:** sitting down in
first person "the head camera doesn't turn with the body and starts to jitter" → **Stabilization** (IC's tooltip:
off = the camera tracks the head exactly; the sit-down idle's head motion is copied 1:1, and the sit transition is
not smoothed); "a noticeable switch in camera when eating, like the height changes" → **Advanced.bCameraTransition**
(IC's blend between its camera states; off = a cut from the first-person camera to the head anchor). Zen.json now
has `bCameraTransition = true` and all 11 `Stabilization.*.bEnable = true` again (IC's defaults; parameters were
already IC's: head follow 0.35, max offset 6, speed 14). Backup: scratchpad `Zen.before-stabilization.json`.
Everything else in the body-only profile stays (free look, yaw smoothing, sway, free camera, dialogue/vanity off).

**1.5.8:** the SmoothCam hold is decided in a hook on `PlayerCamera::Update` (TESCamera vfunc 02) installed at
`kDataLoaded`, i.e. after SmoothCam's and IC's hooks, so it runs first in the chain and before SmoothCam's update
of the same frame; the log names the module the vtable slot pointed at before. Same decision (IC mode 2, pending
flag, or sit/sleep state with `ThirdPersonBody=1`). Deployed into Patch Collection 2026-11-08 ~22:40 (Debug=1
kept). **Unverified:** bite with no first-frame offset; chair without jitter and turning with the body; eating
blend. If the jitter persists with Stabilization on, the next knob is `fHeadFollowStrength` (lower = less head
motion) in the Furniture entry.

## 2026-11-08 night: 1.5.8 reverted — the camera vtable slot is never called; profile change reverted too

**1.5.8 test (22:33):** `SmoothCam interface obtained (V2)` and `PlayerCamera::Update hooked at data load (slot
previously SceneDirector.dll+0xAD7A0)`, yet **no `Holding …` line at all**: the game does not call the player
camera's Update through the PlayerCamera vtable slot (SceneDirector's hook there is as dead as ours was). So
SmoothCam's offset was back for the whole bite and the whole sit (`frustumW=2.4054` throughout), on top of the two
IC settings turned on an hour earlier — the curator: "you made things back to how they were when we started".

**1.5.9:** the hold decision is back in the `PlayerCharacter::Update` hook (vfunc 0xAD), verified in 1.5.5 and
1.5.7; the one-frame offset at a bite's first frame comes with it (the player update runs after the camera update;
IC's hook that would be earlier runs on a Papyrus thread, where SmoothCam refuses requests). Zen.json reverted to
`Zen.before-stabilization.json`: camera transitions off, all Stabilization off — the curator's body-only profile.
Deployed 2026-11-08 ~22:45 (Debug=1 kept). This is the state verified at 22:23: FOV 100 in every state, a chair =
IC's head camera from the first frame, a bite = IC's head camera with SmoothCam's offset on its first frame only.

**Open, and a design conflict rather than a bug:** with IC's head camera and IC's stabilization / transitions off,
a chair's camera copies the sit idle's head motion (jitter), does not follow the body's turn during the sit-down,
and a bite cuts from the first-person camera to the head anchor (height jump). IC's own remedies are exactly the
two settings the curator rejected as "IC doing more than the body". Remaining knobs, untested: a *weaker*
Stabilization on the Furniture entry alone (`fHeadFollowStrength` below 0.35, `fSmoothingSpeed` above 14) instead of
IC's default; transitions on with a much faster blend if IC exposes `fCameraSpeed` for it (string present in the
DLL, not in the profile); or `ThirdPersonBody=0` again (vanilla third person on chairs, verified clean) and the
head camera only for scripted animations.

## 2026-11-08 night: vanilla chairs chosen; 1.6.0 decides the hold late in the frame and measures the bite cut

**Decision:** the curator chose the vanilla camera on chairs (`ThirdPersonBody=0` again, both ini copies; verified
clean this afternoon) and asked to fix the two blemishes on a bite: SmoothCam's offset on the first frame, and the
hard cut from the first-person camera to IC's head camera.

**First frame:** the traces give the frame order. IC's ForceThirdPerson hook raises the pending flag on a Papyrus
thread during frame N; the `[cam]` line of frame N (written from `HUDMenu::AdvanceMovie`, late in the frame) already
shows `pend=1` and the engine's `cam=9`; IC's camera update consumes the flag in frame N+1, where SmoothCam's offset
landed once; `PlayerCharacter::Update` runs after that camera update, so the hold decided there was a frame late.
**1.6.0** decides the hold in the `HUDMenu::AdvanceMovie` tick as well (now installed whenever the hold is on, not
only with Debug=1; the trace functions stay Debug-gated), i.e. late in frame N, ahead of SmoothCam's update in N+1.
The PlayerCharacter::Update decision stays as the second point. Main thread in both, so SmoothCam accepts.

**The cut:** IC places the head camera from the head bone plus per-action offsets in the profile
(`Body/Action/<action>/fForward|fRight|fUp`, all 0 for `Animation`, the action eating is). To put the head camera
where the first-person camera was, the difference has to be measured: 1.6.0 logs, for 4 frames after every
camera-state / IC-state / mode change, the camera root relative to the player in the player's frame
(`[campos] cam=… ic=… fwd= right= up= near=`). The bite's first `[campos]` lines before and after the switch give
the forward / up delta to enter as `Body/Action/Animation` offsets in Zen.json. Deployed 2026-11-08 ~23:00
(Debug=1 kept for the measurement). **Unverified:** first-frame offset gone; cut delta still to be measured.

## 2026-11-08 late night: 1.6.0 verified; the bite's cut explained; 1.7.0 + a profile offset close it

**1.6.0 test (22:48 launch):** `Holding SmoothCam's camera` 2 ms after IC's hook on both bites, `frustumW=3.1284`
throughout - **the first-frame SmoothCam offset is gone (verified in the log).** Chair = `cam=5 … mode=3 fov=100`,
the vanilla furniture camera (verified).

**What the `[campos]` lines showed for a bite** (camera root relative to the player, in the player's frame):

| frame | engine cam | IC state | fwd | right | up |
|---|---|---|---|---|---|
| before | 0 FirstPerson | FirstPerson | 0.00 | 0.00 | 120.5-121.2 |
| N (IC's hook fires) | 9 ThirdPerson | FirstPerson | 0.00 | 0.00 | 121.07 |
| N+1 | 9 | ThirdPerson, mode 2 | **-169.92** (bite 1) / **-80.66** (bite 2) | 0 / 30 | **205** / **129** |
| N+2 on | 9 | ThirdPerson, mode 2 | 8.65 / 10.64-10.85 | 13.3 / 3.0 | 115.6 / 122.8 |
| end | 0 | ThirdPerson for one frame | 15.5 | ~2 | 123-124 |
| back in 1P | 0 | FirstPerson | 0.00 | 0.00 | 120.5 then a 123.3 → 122.2 bob |

So the "height cut" is two things: **one frame of the vanilla third-person camera from behind the player** (N+1:
IC enters its ThirdPersonState that frame but only writes its own position from the next), and a steady **~10-unit
forward jump** into the head camera (right/up vary with the pose: bite 1 came 0.13 s after a 3P→1P switch with the
body still turning, bite 2 after 2.4 s standing in 1P and is the clean sample).

**Where the head camera sits (disassembly, IC 2.0.0.2226 with its .pdb):** `CAMERA::ThirdPersonState::OnUpdate`
(RVA 39B60) copies the profile's `Camera/Firstperson/{forward, up, right}` (its `Combat` set with a weapon drawn;
`ProfileCamera` hangs off Plugin+220h, the struct is laid out forward/up/right, loader at E7CBE) into the Manager's
Modifier (+8 / +0Ch / +4), and `CAMERA::Manager::BasePosition` (35EC0, head-anchor branch - taken for every state
above IronSight) returns `SmoothHeadAnchor(head node) + scale × ((forward + 8) × bodyForward + right × bodyRight +
(up + 1) × bodyUp)`; `Manager::Update` (32490) adds that to the captured camera position and writes the camera
root (modes 1 and 2 only - in mode 0, IC's plain first person, the offsets never apply, so this knob is free for
the head camera). The vanilla first-person camera is on the root's axis ~120.5 up; IC's built-in +8 plus the head
node's own 1-3 units forward is the measured 8.7-10.9. **Zen.json `Camera/Firstperson/forward = -10` (main and
Combat)** puts the head camera where the first-person camera was (up/right left at 0: ±2-5 and 3-13 between the
two bites, pose-dependent). `Body/Action/Animation/f*` (named in the previous section) are BODY offsets - the body
relative to the camera in IC's first-person mode - not the camera's; wrong lead.

**1.7.0 `HoldCameraOnHeadCameraEntry=1`:** `PlayerCharacter::Update` (after the camera update) keeps the previous
frame's camera-root transform (`local` + `NiAVObject::Update`) on the one frame where IC's state has just gone
FirstPerson → ThirdPerson with mode 2 on the engine's ThirdPerson camera, so the view goes first-person camera →
head camera with no third-person frame between. The player-update hook is now installed when either hold is on;
`g_scManager` is cached whenever IC 2.0 is present. One info line per entry. Built + deployed to Patch Collection
2026-11-08 23:17, Debug=1 kept for one more `[campos]` reading. **Unverified in game:** the held frame, the
offset's effect (expect `fwd≈0` on the N+2 lines), and whether the residual up/right wobble still reads as a cut.
The end of a bite still cuts ~5 units back (the head leans forward during the animation; nothing constant fixes it).

## 2026-11-08 23:21: 1.7.0 + the -10 offset verified on five bites; what is left

Five bites, 1.7.0 with `Camera/Firstperson/forward = -10`, Debug=1 (`[campos]` = camera root vs player, player frame):

| bite | frame N+1 (held) | N+2 on: fwd / right / up | end of the bite (last head-camera frame) |
|---|---|---|---|
| 1 | 0.00 / 0.00 / 120.50 | 1.07-1.21 / 1.0-1.1 / 122.4 | 5.79 / 0 / 123.3 |
| 2 | 0.00 / 0.00 / 120.50 | 0.13 / 2.4 / 122.6 | 9.40 / -0.4 / 120.7 |
| 3 | 0.00 / 0.00 / 120.50 | -1.7..-1.4 / -1.4 / 121.3 | 11.45 / 0.4 / 119.4 |
| 4 | 0.00 / 0.00 / 120.50 | 1.56 / -0.95 / 121.7 | 10.65 / 0.3 / 120.3 |
| 5 | 0.00 / 0.00 / 120.50 | -0.2 / -4.4 / 117.3 | 4.06 / -0.5 / 124.6 |

First person before each bite: 0 / 0 / 120.5-120.9. **Verified:** `Head camera entered` once per bite, and that
frame's camera is the first-person transform (it was -170 / 0 / 205 and -81 / 30 / 129 in the 22:48 log) - the
third-person flash is gone. The head camera then starts within 1.7 units forward/back of the first-person camera
(was 8.7-10.9), 1-4 units sideways and 1-3 units higher (bite 5: 3 lower) - the pose, not a constant.

**Still there:**
- **The end of a bite** cuts 4-11.5 units back: the head camera is 4-11 units ahead of the root on the animation's
  last frame (the head leans forward during the eat), then the engine's first-person camera is back on the axis
  (120.5, then the 1P camera's own 123.3 -> 122.2 bob). No constant offset fixes it; only an exit blend would
  (IC's own `bCameraTransition` is the rejected whole-camera version; a plugin-side blend of the last head-camera
  position into the first-person one over ~150 ms is possible, not built; **the curator chose to leave it**, 2026-11-08).
- **Bite 2 dropped out for 0.6 s mid-animation:** 42.032-42.649 IC's mode went 2 -> 3 with its state still
  ThirdPerson and the body request still up (`tp=1`), i.e. the plain third-person camera (near 15, SmoothCam's
  offset back: `frustumW=2.4054`; the hold released and re-took correctly), then mode 2 again with no second hook
  call. SetMode's zoom check (vanilla third-person zoom must stay <= -0.275) is the only path to mode 3 with `tp=1`;
  a mouse-wheel tick during the bite would do exactly that (IC hooks the wheel in these states). Not reproduced in
  the other four; cause open.
- IC's `UpdateNearDistance` lerps the near plane 7.7-15 in these states (10.5 in plain first person); with the camera
  now 2 units behind the head anchor nothing of the head showed in five bites, but a near plane below ~8 could.

Debug=0 in Patch Collection's ini since 23:25 (repo copy identical). Nothing committed.

## 2026-11-09: 1.8.0 - the food was sliced by the near plane in the head camera

**Report (recording 2026-11-08 23:59, Ark, eating bread in first person):** as the hand brings the bread to the
mouth it turns into a thin crescent - the camera's near plane cutting through it, the flat cut face visible - and the
hand is cut the same way; the bread is whole only while it is still further away. Camera position was right (1.7.0
+ the -10 offset): this is clipping, not placement.

**Cause (disassembly):** `CAMERA::Manager::UpdateNearDistance` (RVA 36BD0) sets the near plane every frame. In a
third-person state not zoomed onto the head it writes `fNearDistanceDefault` (15). In IC's first-person state **and
in a third-person state zoomed to <= -0.27 - the head camera -** it runs the profile's pitch rule instead:
`fNearDistanceMax` (15) while the camera looks less than `fNearDistanceStartAngle` (15 deg) down, lerping to
`fNearDistanceMin` (4) at `fNearDistanceEndAngle` (50 deg down) (Combat set with a weapon drawn; a fixed 2.0 for
the Sex camera); the value is smoothed (lerp 0.15 per frame) and written to the NiCamera's `fNear` and the game's
`fNearDistance` whenever it is more than 0.05 off. The 1.7.0 log shows exactly that in the bites: `near=10.1-10.5`
looking a little down, 15 when level. The mouth is ~10 units ahead of the camera, so the food is inside the near
plane for most of the animation. (In plain first person the same rule is what keeps the body from clipping when you
look down - the 1P view is designed around 15.)

**Fix, 1.8.0 `HeadCameraNearDistance=4`** (both ini copies): in `PlayerCharacter::Update`, after IC's write, while
IC's mode is 2 the NiCamera's `fNear` and the `fNearDistance:Display` setting are capped at the value (4 = IC's own
minimum, which it already uses when you look 50 deg down, so no new depth-precision regime); logged once. IC
rewrites its own value the frame the head camera ends (it writes whenever the plane is > 0.05 off its smoothed
value), so plain first person and third person are untouched. 0 = leave IC's rule. Rejected alternative: lowering
`Advanced/fNearDistanceMax` in Zen.json, which would change plain first person too. Built 2026-11-09 ~00:10 (`compiled/` updated); the Patch Collection copy landed once the
game was closed (its DLL had been locked), so the next launch runs 1.8.0. **Verified in game 2026-11-09 00:10** (four bites: the log's `near plane 10.53 -> 4.0`
line, the curator: "food looks fine").

## 2026-11-13: players stuck on stairs = IC's collision bumper (profile change, no DLL change)

**Report:** players kept getting stuck walking up stairs; with Improved Camera disabled it was "barely an issue"
(curator). SkyParkour's Auto Parkour was ruled out by the curator.

**Cause (IC 2.0.0.2226's own PDB, `dumpbin /disasm` with the PDB beside the DLL, so every function has its name):**
IC replaces the player's character-controller shape. `BODY::BodyBumper::Update` (RVA 24A70, called from
`BODY::Manager::Update` every frame) finds the controller's convex hull (`FindControllerConvexShape`) and swaps in
`CreateModifiedConvexShape(state, forward, back, side)` (RVA 25440), set on the controller through its vtable
`+0x128`. That function copies every hull vertex and, with `t` = 0 at the back-most vertex and 1 at the front-most
(local +Y), sets `y += t*forward - (1-t)*back`, then `x += side` for `x > 0` and `x -= side` for `x < 0`; the
result becomes a new `hkpConvexVerticesShape` (convex radius 0.05). **No height limit:** the hull's feet are stretched
45 units forward like its chest, so its flat front-bottom edge sits over the next one or two treads and meets a stair
riser as a vertical wall. Ramp-collision stairs mostly still work; real step collision blocks. For races whose
controller is a two-capsule list shape (werewolves), the capsules instead get `fWerewolfBumperOffset` added to their
radius, with the ends moved in to keep the height.

- **When it is on:** `BODY::Manager::Update` (2A20F) passes "IC camera mode is 1 or 2, or the camera is not in first
  person": IC's first person, its head camera, and third person. Off only in a plain first-person state outside IC's
  modes; turning it off rebuilds the hull with 0, 0, 0 (an exact copy of the original).
- **Settings** (`from_json<ProfileAdvanced>`, Plugin `+0x1C0`): `+8 fForwardBumperOffset` (default 45), `+0xC
  fSideBumperOffset` (15), `+0x10 fBackBumperOffset` (15), `+0x14 fWerewolfBumperOffset` (15). Zen.json shipped IC's
  defaults.
- A hull already rebuilt is cached (state 2) and takes new offsets only after a turn-off: IC's menu note "Collision
  changes only take affect when you next go into third person". A fresh launch reads the profile.

**Change (option 1, test + fix in one):** Zen.json `Advanced` bumper offsets 45/15/15/15 → **0/0/0/0** (Zenderal -
Settings, 2026-11-13). The hull is then the vanilla one. Possible cost: IC's camera sits on the head, ahead of the hull's
centre, so pressing face-first into a wall may show its inside. If that is not acceptable, **option 2:** hook RVA 25440
in this DLL and stretch only the vertices above step height, so the upper hull keeps the camera out of walls and the
feet stay vanilla. **Unverified in game.**

## 2026-11-13: 1.9.0 - a creature race on the player rides in a vanilla third person (Centurion Armor)

**Report (curator, 17:33):** "calling the Centurion armor works but once inside the POV is broken and all I can see is
the inside of the armor, there doesn't seem to be a way to get out either." Recording `2026.11.13 - 17.30.15.04.mp4`,
last 40 s: a first-person view from the Centurion's head height with its gun arms either side, then the inside of the
torso's cog cluster. Never a third person.

**Cause.** Prophecy's ride (`ZP_CenturionRideOn`) makes the player the armor race with `SetRace`. The list plays in
IC's first person, so IC's first-person body simply put the camera on the new body's head node, inside the mech. The
Papyrus `Game.ForceThirdPerson()` the boarding script made before the swap did not help: this log shows it becoming
IC's head camera at 17:32:17 and 17:32:21 (`TakeOverForcedThirdPerson=1`), which ended by itself a second after the
3D reload. A third person under SmoothCam would not have helped either: SmoothCam anchors its camera on
`NPC Spine1 [Spn1]` (its DLL's only spine string), and the Centurion skeleton (`centurionskeleton.nif`) names that bone
`NPC Spine [Spn1]`. The vanilla third-person camera instead reads the skeleton's own `Camera3rd [Cam3]` node, which the
mod's skeleton carries - that is the camera the mod's author played with.

**Fix, 1.9.0 `[CreatureRace] ThirdPerson=1`** (`UpdateCreatureRide`, in the `PlayerCharacter::Update` hook): while
the player's race has no `ActorTypeNPC` keyword (`013794`; the Centurion race carries `ActorTypeDwarven` only), (1)
`PlayerCamera::ForceThirdPerson()` whenever the camera is first person, (2) IC's ForceThirdPerson hook byte
`+B3EDA` turned je -> jmp for the ride only (the `TakeOverForcedThirdPerson=0` byte; restored after) and its pending
flag `+235h` cleared every frame, so IC stays out (with `ThirdPersonBody=0` a third-person camera is mode 3 to it), and
(3) SmoothCam's camera held through the existing `DecideSmoothCamHold` (`|| g_creatureRide`), so the vanilla camera
runs on `Camera3rd`. When a playable race is back: byte restored, SmoothCam released, and `ForceFirstPerson()` if the
ride began in first person. The boarding script no longer calls `Game.ForceThirdPerson()`. Deployed into Patch
Collection (DLL + the ini section appended to the live ini). **Unverified in game.** The rule is race-wide: any
future player race without `ActorTypeNPC` gets the same treatment; the log names the race.

The way out was the second half of the report: the Favorites menu's *Climb out* only selected the dismount spell as
the breath to cast with Shout, and the power cannot be cast with fighting controls off. Now the menu entry ends the
ride at once and the Sneak key climbs out too ([`Prophecy.md`](Prophecy.md), Centurion Armor).

## 2026-12-05: Improved Camera 2.0.0.2326 is not recognised - every 2.0 patch is off

**Report (curator):** third person looks like a higher FOV since installing the latest Improved Camera.

**Finding:** the list's IC is now **2.0.0.2326** (`ImprovedCameraSE-2.0.0.2326-RelWithDebInfo.zip`, installed
2026-11-28; DLL TimeDateStamp `6B0895BE`, md5 `f3c670c3...`; was 2.0.0.2226 `6ADFE470`). ZenICSheatheFix 1.9.0 logs
`ImprovedCameraSE.dll bytes at RVA 78276 / 367DC match neither build 1.1.2.4228 nor 2.0.0.2226 - NOT patched`, and
everything IC-2.0-related hangs off `g_ic2Module`, which is only set on a byte match: the FOV hands-off stub,
`CameraFOV=0`, `ThirdPersonBody=0`, the SmoothCam hold, the entry-frame hold, the near-plane cap and the creature-race
third person are ALL inactive. The other camera mods are unchanged (checked the same day): FOV mod 100/100 with the
third-person override at 100 (Settings outranks it), SmoothCam offsets -15, CINEMACAM `CustomFov=0` and zooms off,
Zen.json untouched (`fThirdPerson` 100).

**Why that is a higher FOV:** 2326's `CAMERA::Manager::UpdateFOV` (now RVA ~34700; disassembled with its shipped pdb)
is the same routine recompiled: IC state at `[rbx+1B8h]`, hands-off only for state 3 (Free) and states 30 / 34
(`add eax,-30 ; test eax,0FFFFFFFBh` - the state enum has shifted, Cinematic is no longer 29: re-read the ToString
table), everything else lerps to the profile FOV and stores it (`movss [rdi+rbp],xmm6` at 34B2E, a single store now).
So in third person IC again writes its 100 over SmoothCam's 100 - 15 = 85 every frame: 15 degrees wider. Chairs,
mounts and eating are back on IC's own behaviour too (head camera on chairs, SmoothCam's zoom and the near-plane
slicing in the eating view).

**To fix:** port the patch to 2326 as a third gated build (sites moved and some byte patterns changed: the cmp 3 / cmp
1Dh pair and the SetMode Animation branch no longer match; the worldFOV store context matches once at 34B29, the
pending-flag store twice at B5117 / B5157, the -0.275 zoom writes at 368BB / 3F8D7; manager offsets +1A0 / +1B8 / +23C /
+264 unchanged). The 2226 zip is no longer on disk, and the list ships `mods\ImprovedCameraSE` by Include rule, so a
compile now would ship 2326 with the patch inactive. Fixed the same day by 1.10.0, below.

## 2026-12-05: 1.10.0: 2.0.0.2326 supported as a third gated build

The curator chose the port over a rollback. The 2.0 builds now share one table (`Ic2Build` in `src/main.cpp`: every
RVA, context array, the state-name list and IC's own hands-off states), `Patch()` picks the build whose UpdateFOV gate
bytes match, and every function reads its addresses through `g_b`. 2226 keeps working unchanged.

| What | 2226 | 2326 |
|---|---|---|
| Build check (UpdateFOV state gate) | 367DC, 24 bytes | 347B0, 35 bytes |
| Window replaced by the stub jump | 367DC, 18 bytes | 347B6, 23 bytes |
| Lerp path / hands-off path | 367EE / 36ACB | 347CD / 34A96 |
| IC's own hands-off states | 3 Free, 29 Cinematic | 3 Free, 30 Cinematic, 34 SexTFC |
| Queued FOV in the hands-off path | `movaps xmm6,xmm1` 36ADD | `movaps xmm7,xmm1` 34AA8 |
| Camera FOV stores (`CameraFOV=0`) | 368FB, 36B63 | 348B9 (`movss [rax],xmm7` after GetRuntimeData2), 34B2E |
| SetMode Animation branch / force call / exit | 34B46 / 34B64 / 34CFB | 32A0A / 32A26 / 32AD5 |
| ForceThirdPerson hook func / its `je` | B3EB0 / B3EDA | B5130 / B515A |
| SetMode pending block / its `je` | 34A9F / 34AA6 | 32963 / 3296A |
| FurnitureState::OnEnter zoom | 395FB | 379AB |
| AnimationState::OnEnter force / cart zoom / from first person | 3CF71 / 3CFD3 / 3D077 | 3B9D1 / 3BA33 / 3BABC |
| Getters: Manager / Plugin | 2E9C0 / 2570 | 1B210 / 17C0 |
| SetMode entry | 34A30 | 328F0 |

Differences that mattered: the 2326 gate clobbers `eax` inside the replaced window (`add eax,-30`), which neither path
reads afterwards; the lerp path's store is a 4-byte `movss [rax],xmm7`; the from-first-person check in
AnimationState::OnEnter is an inlined `cmp [rdi+28h],rax` (32-byte context). The camera-state enum has **Stats Menu at
25**, every later id one higher, Unknown 35: `HandsOffFOVStates` now runs to 35 in the code default and both ini
copies (an id the build lacks is ignored at info level). Manager fields, the Modifier, `BasePosition`'s +8 / +1 head
constants and the zoom value are unchanged, so the SmoothCam hold, the entry-frame hold, the near-plane cap, the
creature-race third person and Zen.json's `Camera/Firstperson/forward = -10` carry over as they are.

What the unpatched 2326 did to third person, for the record: its lerp path writes the engine's FOV modifier global
(`HOOK::VARIABLE::fWorldFOVModifier`, 34A8D) from the third-person state's FOV-control node every frame. That global is
where SmoothCam's per-state offsets live, so they were erased each frame and third person sat at the base 100.

Every 2326 context array was checked against the installed DLL (`tools/verify-sites.py`: all 13 match, each patch range
inside its context) before the build. Built and deployed to Patch Collection 2026-12-05 21:05 (`compiled/` updated).
**Unverified in game.** The log should open with `ImprovedCameraSE.dll is build 2.0.0.2326` and a `Patched` line per site.

## 2026-12-06: the first-person arms are not drawn from IC's camera (found for MusketHandling 1.8.4)

Not a change to this plugin, but a trap for anything that lines first-person geometry up with the view. The game
draws the 1P arms and weapon with their own `NiCamera` (ID 107123), placed at the first-person camera node
(`FirstPersonState::firstPersonCameraObj`, the 1P skeleton's `Camera1st`, read through ID 50786) with the world
camera's rotation. IC moves only the world camera: the scene and the HUD dot. IC's hook in 107123
(`NiCamera_Projection_FirstPerson`, +0x106) changes only the 1P FOV. IC's camera is the 3P head anchor, ~16 units
beside `Camera1st` while strafing and ~1 unit standing. So anything lined up with the world camera's ray in first person is
drawn up to 16 units off; line it up with `firstPersonCameraObj` instead.

IC 2.0.0.2326's `CAMERA::Manager::ResolveWeaponPositions` (RVA 0x34330) does add (IC camera - vanilla camera) to the 1P
`WEAPON` / magic nodes inside its `PlayerCamera::Update` hook when its conditions hold. MusketHandling 1.8.3 blamed it
for the strafe offset, but in this setup it never moved the gun (the log right before drawing still read 16 units).
Details: [`MusketHandling.md`](MusketHandling.md) section 5.

### Porting to a new Improved Camera build

IC ships its `.pdb`, so a port is mechanical:

1. `dumpbin /disasm ImprovedCameraSE.dll > ic.txt` from a VS developer prompt, with the `.pdb` beside the DLL.
2. `python tools/icdump.py ic.txt "?UpdateFOV@Manager@CAMERA@@" "?SetMode@Manager@CAMERA@@" "?func@ForceThirdPerson@MISC@HOOK@@"
   "?OnEnter@FurnitureState@CAMERA@@" "?OnEnter@AnimationState@CAMERA@@"` prints each routine with its bytes; find the
   same instructions as in the table above. Re-read `?ToString@CameraState@CAMERA@@` for the state enum.
3. Add the arrays and an `Ic2Build` entry in `src/main.cpp`, add the build to `SITES` in `tools/verify-sites.py`, and
   run it against the DLL until every site matches.
4. Build, deploy into Patch Collection, read `ZenICSheatheFix.log`'s first lines after a launch.

**After any Improved Camera update, read that log's first lines**: an unknown build turns every fix off, and since
1.10.0 the warning says so.

## 2026-12-07: 1.10.1, a debug watch on the camera state (prologue third person)

On the ship before character creation, the engine camera goes to third person as the loading screen closes. It
stays there through Enderal's wake-up (`TG05_Knockout` / `TG05_GetUp`), with no `ForceThirdPerson` call reaching
IC's hook (ZenCCCStandDown 1.3.0 log, [`CCCStandDown.md`](CCCStandDown.md)).

`Debug=1` now also arms DR2 on `PlayerCamera::currentState` (8 bytes). Every switch into the third-person state is
logged as `[watch] camera -> THIRD PERSON, written just before <module+offset> | callers: ...`, with 16 stack
frames. Hits are buffered (256) and flushed when the HUD next advances.

Nothing else changed. With `Debug=0` the watch is off.

## 2026-12-07: 1.11.0, the prologue's forced third person is IC's (fifth ThirdPersonBody site)

The 1.10.1 watch caught it (11:23 run, with a raw stack scan). `TESCamera::SetState` (ID 33026) was reached from the
engine's `ForceThirdPerson` (return `SkyrimSE.exe+0x8F8F83`; a plugin's `SetState` hook stub sat between), called
from **`ImprovedCameraSE.dll+0x368B6`, `CAMERA::FirstPersonState::OnUpdate`**, called in turn from
`Manager::UpdateCameraState` and then `Manager::Update`.

`FirstPersonState::OnUpdate` reads IC's body snapshot (`g_bodySnapshot`, dword at `+0x310278` = the ActionState's
`GetState()`). When it is 1 it calls `ForceThirdPerson` and zooms the third-person camera to the head (-0.275). This
is IC's head camera; with `ThirdPersonBody=0` it ends as a plain third person with the head hidden (the curator's
headless screenshot; Skycap's "zooms in and deletes the head").

`BODY::Manager::UpdateActionState` sets state 1 (`AIActionState`, the first case of its jump table) when
`Actor::IsAnimationDriven()` is true (`+0x29ABE`). That covers every AI/animation-driven player moment. In Enderal's
prologue those are the ship wake-up (`TG05_Knockout` / `TG05_GetUp`) and Rocio's scene, so the switch came about a
second after the ship's loading screen in every run. The vanilla game keeps those moments in first person.

**Fix:** a fifth `ThirdPersonBody=0` site for build 2326. At `+0x368A8`, `jne +1F` becomes `jmp +1F`; the 36 bytes
from `+0x368A5` are verified. IC now stays in first person while the player is animation-driven, everywhere in the
game, not only in the prologue. The 2226 table is unchanged. Before character creation ZenCCCStandDown still hides
the placeholder body in first person.

Expected log line: `Patched ImprovedCameraSE.dll+368A8: FirstPersonState::OnUpdate no longer forces third person +
zooms to the head while the player is AI/animation-driven`. **Unverified in game.**

## 2026-12-07: 1.11.1 trace and 1.12.0 (white flash, body around the camera)

**1.11.1:** the debug camera trace runs from `PlayerCharacter::Update`.
- `HUDMenu::AdvanceMovie` was not called for 40 s in the ship scene (11:36:14 to 11:36:54), so the trace was blind.
- The hardware watch re-arms every 5 s, because debug registers only reach threads that existed when it was armed.

**1.12.0, the white flash** (curator: "massive bright flashes on certain interactions with Sirius", seen elsewhere too).
- Cinematic Conversation Camera hands first person back at 12:06:07.876 and 12:08:04.13 (12:05 recording at 48.9 s
  and 165.1 s).
- On both frames `PlayerCamera::worldFOV` read 0.00, and the next frame was built with a zero-width frustum
  (`frustumW=0.0000`).
- The picture went white for 1 to 4 s, fading.
- The watch never named the zero write. It skipped writes from IC's lerp store and from `FirstPersonFOV.dll`, so the
  writer is one of those two.
- `ZeroFOVGuard=1` puts any `worldFOV` below 1 back to the first-person FOV (or 90), from both `PlayerCharacter::Update`
  and `HUDMenu::AdvanceMovie`, and logs `[FOVGuard]`. The HUD hook now always loads.
- The watch now also logs skipped writers when they write below 1.

**1.12.0, the body around the camera** (curator: "forces third person before the ship fight").
- The engine camera was first person, while IC was in its Animation state at mode 3 (not in control, `tp=1`,
  12:07:18.9 to 12:07:29.9).
- The engine's first-person camera stands at the origin's eye height, and IC still draws the animated third-person
  body around it.
- `[ImprovedCamera2] HideBodyWhenNotInControl=1` culls the body's geometry while the engine camera is first person and
  IC's mode is 3. That is the vanilla first-person view, with no body.
- Only the meshes it culled are shown again. Log: `[NotInControl]`.

Both are unverified in game.

## 1.12.1 (2026-12-07): debug dump crash fixed, zoom traced

**Crash 13:50:45** (`ZenICSheatheFix.dll+0x16DC6`, read at `0x7FFF415CFFE6`): the `Debug=1` write watch dumps the
code bytes 48 either side of every executable non-module stack value (to name hook stubs) and read them
unchecked; a stub at the end of its region put the dump into an unmapped page. The dump is now clamped to the
`VirtualQuery` region. Only `Debug=1` builds ran it (Patch Collection's ini still has it on for the FOV watch).

**Third person "further back than the SmoothCam preset"** (curator, same session): not the FOV. `worldFOV` reads
100 in third person, but SmoothCam sets the render frustum itself: `frustumW` 2.4054 = 85° (100 = 3.1284), and every
switch into third person shows one frame at 100 then SmoothCam's 85 (`fovOffset -15`). The distance is
SmoothCam's preset `zoomOffset` on top of `ThirdPersonState`'s zoom offsets, which the trace did not record; 1.12.1
logs `[zoom] target/current/saved/pitch` on change with the camera and IC state. Cause open.

## 1.13.0 (2026-12-08): the third-person zoom-out in menus

**Report** (curator, video 2026-12-08 23:18): in third person, opening a pausing menu over the game (the Prophecy
list menu, a "Which element...?" message box, the journal) pulls the view back and wider; it snaps back when the menu
closes.

**Trace** (`Debug=1`, 23:18:24.889 and 23:18:30.861): at the menu's opening frame `frustumW` jumps 1.5155 -> 2.4054
and stays there until 23:18:26.922 / 23:18:33.257 (menu closed). Camera state (9), `worldFOV` (85), IC's state and
the `ThirdPersonState` zoom offsets do not change. 1.5155 is SmoothCam's combat-melee view (preset `fovOffset -25`
in combat); 2.4054 is the plain worldFOV 85. So while the game is paused the camera's projection goes back to the
game's own, and SmoothCam does not run to narrow it again. (The 2026-12-07 "further back" report is likely the same
thing: worldFOV 85 against SmoothCam's 60-70.)

**Fix**: `[General] HoldFrustumInMenus=1`. Every unpaused frame in the third-person state the world NiCamera's
frustum is remembered; while `UI::GameIsPaused()` and the camera is still in the third-person state, its
left/right/top/bottom are put back to that and `UpdateWorldData` recomputes `worldToCam`. Runs in both
PlayerCharacter::Update and HUDMenu::AdvanceMovie. Log: `[MenuFrustum]` once per menu.

**Watch**: `Debug=1` now also sets DR3 on `viewFrustum.fRight` and logs `[watch] frustum.right a -> b written just
before ...`: if the hold does not show in game, that names the writer and when it runs in the frame.

Unverified in game.

**1.13.1 (same night): 1.13.0 changed nothing on screen.** Its restore ran (six `[MenuFrustum] ... kept` lines), but the
new frustum watch showed the game setting the world camera's perspective again on every paused frame, after both
hooks: `SkyrimSE.exe+0xEF18E4` = ID 70643 +0x144 (the perspective setter: camera, fov in xmm1, ...), called from ID
107125 +0xE9 < 106592 < 106437 (the draw path). Unpaused, the game calls the same setter from 107127 and SmoothCam
overwrites it. 1.13.1 hooks the call at 107125 +0xE9 (E8 rel32, checked before writing; AE only) and puts the held
frustum back right after it, for the world camera of a paused third-person frame. The watch logs only its first 40
frustum writes and never this plugin's own. Unverified in game.

The SmoothCam API Bridge for Cinemacam (Nexus 197933 optional file; installed and removed again 2026-12-08) is for setups WITHOUT
SmoothCam: with SmoothCam installed it does nothing by its own description, and it only hands the camera between
mods; it does not touch the paused-menu projection.

**1.13.2: one hook on the setter itself.** 1.13.1 left blinking in some menus and the full zoom-out in the Esc menu
(video 23:34:46). The watch showed why: on every paused frame the setter ID 70643 is also called from
`SkyrimSE.exe+0x15379EB` by four render passes (`+0x1520817`, `+0x151F121`, `+0x151F520`, `+0x151FB54`) and from
107127, each with the plain FOV 85, so the passes disagreed (blink) or the later ones won (Esc). 1.13.2 detours 70643
at its entry (prologue `push rbx; sub rsp,80h`, 9 bytes, checked before patching; stub runs them and jumps back).
On the world camera of a paused third-person frame it calls the setter, reads right = C * tan(fov / 2)
(C = 1.3126 on 3360x1440: 85 -> 1.2027), and calls it again with the FOV that gives the remembered width (60 for
SmoothCam's combat view), so every pass builds the same projection, matrices included. The 1.13.0/1.13.1 direct
frustum writes are gone; PlayerCharacter::Update / HUDMenu::AdvanceMovie only remember the running frame's frustum.
Log: `[MenuFrustum] paused menu in third person: perspective fov 85.00 ... -> 60.00 ...`. Unverified in game.

## 1.14.0 (2026-12-26): furniture used from first person hung (Cinemacam 3.0)

**Reports** (Discord, 2026-12-13/14, two players): mining, dirt mounds, ladders and chairs used from first person: the
camera does not go out, the animation hangs or never starts, sound stops, the terrain disappears, no movement.
Third person works. Immersive Interactions' *Unstuck Me* (`ForceThirdPerson` + controls back on) frees them.

**Cause, read from the DLL (not traced in game):** Cinemacam 3.0.2 (2.0.1 -> 3.0.2 on 2026-12-08) has a new
`KeepOwnCamera` (`Cinemacam.dll+0x8F370`, `ViewBlendRuntime.h`), called on its camera updates. When
`PlayerCamera::currentState` is Furniture (5), or 6 / 8 while furniture is in use, it calls `SetState` with the state
the player came from: `cameraStates[0]` (+0xB8) from first person, `cameraStates[9]` (+0x100) from third. First person
then runs over an animation only the third-person body has. No setting for it was found; 2.0.1 has no such code.
No Furniture Camera is not the cause: with Improved Camera installed it lets the engine's call through unless the
camera is third person (its source, `EnterFurniture`). Why sound and terrain go is not explained.

**Fix:** `[Cinemacam] FurnitureFromFirstPerson=1`. At kPostLoad the site is found by signature (one hit in 3.0.2, none in
2.0.1) and 13 bytes at `+0x8F4EA` make the "came from first person" case leave the function: the engine's furniture
camera stays, as verified with 1.5.0 on 2026-11-08. Third person keeps Cinemacam's camera. After a Cinemacam update
check the log: `[Cinemacam] patched Cinemacam.dll+8F4EA: ...`, or a warning that it was not found.

Unverified in game. Backup of 1.13.2: `E:/Zenderal-backups/2026-12-26-icsheathefix-1.13.2/`.

## 2026-12-30: 1.15.0 - the head camera while the wand or the attuned bladestaff is drawn

Curator: "is there a way for us to get the wand and bladestaff combos working in first person?" / "what about forcing
3rd person animations in first person instead?" / "lets try it". Both movesets (Hogwarts in Skyrim, 324 clips; DA Staff
Moveset, 211) ship no first-person clip, so in first person the game plays SIGMA's plain sword / warhammer swing and no
payload tag fires. The clip route (FHR First Person's twins + `hkx_annotate.py`) would cover light attacks only: the
first-person power clip generators keep annotations from becoming events, and the first-person graph has no held
charge. Improved Camera's head camera already shows the third-person body from the eyes for scripted eating, so:

- `[HeadCameraWeapons] Enabled=1`, `Weapon1=000892:Dovapotter.esp` (`0_WarpTypeMagicWand`), `Weapon2=000B95:Zenderal -
  Prophecy.esp;000B97:Zenderal - Prophecy.esp` (`ZP_Bladestaff` keyword, attunement global > 0). Forms resolved on the
  first in-game frame (`LookupForm`), logged; an unresolved rule is inert.
- Each `PlayerCharacter::Update` (`UpdateWeaponHeadCamera`, after the creature ride, which takes precedence): with the
  weapon state WantToDraw / Drawing / Drawn and either hand holding a matching WEAP, and the camera first person, one
  `PlayerCamera::ForceThirdPerson()` - IC's hook raises its pending flag (`TakeOverForcedThirdPerson=1`) and SetMode
  enters mode 2 next frame; the existing SmoothCam hold, entry-frame hold and near-plane cap all key on mode 2 and apply.
  When the weapon state leaves those three (WantToSheathe) or the weapon changes: `ForceFirstPerson()` only if we forced
  it, the camera is not first person and IC's mode is still 2 (a wheel zoom out to a plain third person is kept).
  A listed weapon drawn while already in third person changes nothing.
- Expected trade-offs (told the curator): the camera rides the head bone through the wand flourishes and staff spins
  (IC's Stabilization is off by the curator's choice and has no weapon state; smoothing would have to be ours), the
  end-of-animation cut and the one-off drop to mode 3 seen on bites.

Built and deployed into Patch Collection with the game closed (DLL + ini; backup `E:/Zenderal-backups/2026-12-30-icsheathe-1150/`).
Unverified in game. To check in the log: `[HeadCameraWeapons] Enabled=1 (2 weapon rules)`, both keywords resolved, then
`listed weapon drawn: third person requested` on the draw and `first person restored` on the sheathe.

### 1.15.1 - the camera entering first person counts too

First test (10:56): the save loaded with the wand drawn in third person (`listed weapon drawn: camera already third person,
left as it is`), the curator switched to first person (`cam=0 ic=FirstPerson(0) icMode=0`) and nothing fired: 1.15.0 acted on
the draw transition only. 1.15.1: each frame with a listed weapon out, the engine camera first person, IC mode 0 and no
pending flag, one `ForceThirdPerson()` (at most every 30 frames). So first person with the wand or attuned staff out is
always the head camera; the wheel or view key back to first person re-enters it. Deployed once the game closed; unverified.

### 1.15.2 - the scripted call, not the engine one

Second test (11:00): "it just forces me into 3rd person". Trace: our `PlayerCamera::ForceThirdPerson()` wrote `camera ->
THIRD PERSON`, 8 ms later the camera was first person again (`cam=0 ic=FirstPerson(0) icMode=0 pend=0`), no `[IC hook]`
line ever, and the request repeated every 0.5 s - a flicker of plain third person. As 1.4.1/1.4.2 found, IC's
forced-third-person hook is on the Papyrus native (`Game.ForceThirdPerson`), not on the engine function ID 50796, so the
direct call never raised its pending flag. 1.15.2 dispatches `Game.ForceThirdPerson` / `Game.ForceFirstPerson` through the
Papyrus VM (`DispatchStaticCall`, as HighPolyPlayerHead's `CharGen.LoadPreset`), the path Eating Animations takes; the
half-second cooldown covers the Papyrus latency and the pending flag stops repeats. Curator's words for the goal: "I want
to be in first person using 3rd person animations, to use the wand / staff combos" - that is IC's head camera, which the
engine call never produced. Deployed with the game closed; unverified.

### 1.16.0 - attacks only

1.15.2 verified 11:06-11:10 (`[IC hook] ForceThirdPerson #1`, SmoothCam held, head camera for the whole draw). Curator then:
"is there a way we can first person sprint while holding a wand, or bladestaff, and first person idles with both too ...
like the 3rd person combos only happen when inputing attacks". `AttacksOnly=1`: with the weapon out, `want` also needs the
actor's melee attack state to have left `kNone` within `AttackGrace` seconds (the first-person graph sets it the frame the
key goes down; the third-person graph runs the same attack in parallel, so the MCO clip is already playing when the head
camera arrives two frames later). On the window's end: `Game.ForceFirstPerson` if the head camera is still up. Request
cooldown 10 frames (was 30). Risk to watch: the MCO bookkeeping payloads at the very start of the third-person clip
(`@SGVI|MCO_nextattack` ...) fire while the first-person graph is still the active one; if the first swing of a chain
misbehaves, that is why. Deployed with the game closed; unverified.

### 1.17.0 - the arms rise on the return

1.16.0 verified by the curator's 11:24 recording ("its looking pretty good now"); the one blemish: "the First person idle
just snaps into existance" on the return from the head camera - at 60 fps frame 4.583 s is the head camera with the arms
out of frame, 4.600 s the first-person wand fully in place. `RaiseFirstPersonArms` (PlayerCharacter::Update, after the
engine): armed by the `Game.ForceFirstPerson` restore, starts on the first frame the camera is first person with IC mode 0,
then for `ArmsRaise` s sets the first-person root's (`Get3D(true)`) local z = base - `ArmsDrop` * (1 - t/T)^2 and propagates
(`NiAVObject::Update`); the base is re-read when the engine rewrote the local transform, else recovered from the last set
value, so nothing accumulates. If the engine places the first-person root after this hook the raise will not show: move it
to the HUDMenu::AdvanceMovie tick then. Deployed once the game closed; unverified.

### 1.17.1 / 1.17.2 - the raise never shows; finding the engine's writer

1.17.0: the raise started (log) and nothing moved. 1.17.1 applied it in the HUDMenu::AdvanceMovie tick too with an `[arms]`
trace: the first-person root has no parent (local = world); at PlayerCharacter::Update the engine has rewritten local.z to
its value (6398.48 = the camera height), our write holds through the late tick and moves the right hand 30 units (hand
115.6 -> 85.6), yet the rendered frame never shows it - the engine re-places the first-person model after the late tick
and before the render, or the render path recomputes the first-person transforms itself. 1.17.2 (Debug=1): on a raise's
start the second hardware write slot (DR1, was IC's queued FOV) moves onto `fp->local.translate.z` (`WatchArmsRoot`) and
every writer is logged with its Address Library ID (`WhereWithID`, `REL::Offset2ID`), twelve callers deep; hit buffer
1024. Next build hooks whatever that names (or applies the raise after it).

### 1.17.3 / 1.18.0 - the writer found; the raise moves onto the clavicles

1.17.2 crashed the game at the first flush: `REL::Offset2ID::operator()` aborts on an offset it does not hold (a writer
mid-function); 1.17.3 takes the nearest ID at or below. The watch (11:45): every frame, on the animation job threads
(stack ends in the task pool + KERNEL32 thread start), **ID 40751+0xCC** rewrites the first-person root's local: the
function is `rdi = Get3D(true)` (vfunc 0x378), the player's heading as a Z rotation (sincos) into `local.rotate`,
`[rbx+0x54..0x5C]` = the player's position into `local.translate`, then the same for `Get3D(false)`; caller 40522 right
after a vfunc 0x8F8 call, caller 39089. So the first-person root sits at the player's feet (local = world, no parent)
and is re-placed by the animation job after both main-thread hooks and before the frame is drawn: no main-thread write
to it can show. The camera root and the skeleton's `Camera1st [Cam1]` coincide (trace), so a root offset would also
have moved the camera. 1.18.0: `BSFadeNode::UpdateDownwardPass` (vtable 0x2C) post-hook; when `this` is the
first-person root and a raise runs, the world z of `NPC L/R Clavicle` and every node under them (arms, hands, the
weapon node) is shifted by the raise's offset (`ShiftWorldZ`), the camera bone on the neck chain untouched. The offset
is computed on the main thread (`RaiseFirstPersonArms`, atomics) and the log counts the hook's applications per raise.
If the root is not a BSFadeNode the hook never fires: the start line logs its RTTI name. Deployed with the game closed;
unverified.

### 1.19.0 - 1.20.0 - the return: draw replay (rejected), the full-time head camera measured, a blink

1.18.0 ran (17-21 hook frames per return) and the arms did rise, but the return still read as a pop: the head camera
ends with the body's arms out of shot and the next frame is the first-person camera with its arms up front - two
renderings and a camera change in one frame, which no easing of the arms hides. **1.19.0 `ReturnDraw`**: 1 = `WeaponDraw`
sent to the graph (REFUSED while the weapon counts as drawn, logged), 2 = weapon state reset to sheathed +
`DrawWeaponMagicHands(true)` (plays; curator: "even worse" - the body redraws, the sound replays). Off (`ReturnDraw=0`).
**1.19.1**: the camera-state watch logs the write back to first person too (`camera -> FIRST PERSON`), with the nearest
Address Library ID; a 12:12 run had the head camera drop out four times in two seconds - the 12:16 run (1.19.1) was
clean: every first-person write was this plugin's own restore on the sheathe (ID 33026+0x35 under the VM).
**The full-time head camera (`AttacksOnly=0`) measured on the 12:17 recording**: idle vertical bob 17-40 px peak to peak
at 1440p, moving 40-60 px, sprinting 120-185 px (phase correlation, 1-6 Hz band); IC head bob is already off for every
state in the Zenderal profile, so that is the body animation itself. The real cost is elsewhere: **the third-person idle
holds the wand and the staff low, so from the head the weapon is out of shot whenever the player is not attacking** -
an empty first-person view (frames at 4 s and 16 s). No steadying changes that; only a different idle (an OAR override
of ours with the weapon held in view) would. **1.20.0 `ReturnBlinkOut` / `ReturnBlinkIn`** (default 0 / 0.25): the
engine's own black fade (`Game.FadeOutGame` through the VM) closes as the head camera ends and opens once first person
is drawn, hiding the cut like a blink; applies to every return, the sheathe included. Deployed off; unverified.

### 1.21.0 - `[FirstPersonCombo]`: the head camera route dropped, the combos move into the first-person graph

Curator (12:20): a black fade in combat is "ridiculous ... the opposite of fluid" - `ReturnBlink` stays 0 and is not
offered again. The full-time head camera shows no weapon in the idle (measured and recorded), so the route changed to
first-person clips (SorceryWand.md, 02-build-first-person.py). This plugin now holds the graph-side glue:
`[FirstPersonCombo]` keeps the combo step in a global for OAR, and sends power-attack payload tags to the graph at the
clip's time, direction from Keytrace's held-key effects. Hooks: `PlayerCharacter::Update` (step timing) and the player's
`IAnimationGraphManagerHolder::NotifyAnimationGraph` (`VTABLE_PlayerCharacter[3]`, vfunc 1: TESObjectREFR's bases are
TESForm, BSHandleRefObject, BSTEventSink<BSAnimationGraphEvent>, IAnimationGraphManagerHolder). `[HeadCameraWeapons]
Enabled=0`; its WeaponN list still names the weapons. Debug=1 logs every non-sound graph event sent while a listed
weapon is out in first person. Unverified.

### 1.21.1 - the step per `attackStart`, tags through the graph-event sink

Tested 13:07-13:36 (SorceryWand.md has the full round). Two fixes: **(1)** the first-person graph re-sends `attackStart`
every ~0.25 s of a held click without the attack state returning to None, so the step is now set on every `attackStart`
seen by the `NotifyAnimationGraph` hook before it is forwarded (chain if the last attack was < Window ago and not a
power: step+1, wrap Steps -> WrapTo; else 1), and the ini's Window / power reset run in `PlayerUpdate`. **(2)**
`NotifyAnimationGraph("PIE.$Stupefy")` is refused by the graph (no transition of that name, 6/6), so a due tag is now
delivered as a `BSAnimationGraphEvent{tag "PIE", holder player, payload "$Stupefy"}` straight to the player's own
`BSTEventSink<BSAnimationGraphEvent>::ProcessEvent` (vtable [2]) with the active graph
(`BSAnimationGraphManager::GetRuntimeData().activeGraph`, `graphs[active]` as the `BSTEventSource`) as the source -
Payload Interpreter's and the Rage DLL's sinks on that vtable see it like a clip event. Verified 13:22: three
"Bladestaff cast $Stupefy" lines in the Rage log. `main.cpp` is LF: a CRLF-anchored replace silently misses it.

### 1.22.0 - the arms sit low from the return request, then rise (2026-12-30 17:50)

Curator, after the matched-idle round: *"once a combo is finished / attack, the hands go out of camera view (they do this
already); then first person idle hands raise from the bottom of the camera view into place."* That is 1.18.0's raise,
which rose but one drawn frame late: it started the drop on the frame `RaiseFirstPersonArms` SAW first person, after the
arms had already been drawn in place once. 1.22.0 applies the drop from the request: when the restore dispatches
`Game.ForceFirstPerson`, `g_wcFpRoot` is set to the first-person model and `g_wcRaiseOffset` to `-ArmsDrop` at once, so
the `BSFadeNode::UpdateDownwardPass` hook holds the clavicles and everything under them low while the head camera is
still up (not drawn then), and the first first-person frame already has the arms below the view; the ease then runs
from that value. If first person does not come within 2 s (the player zoomed out) the drop is released. Ini:
`ArmsRaise=0.4 ArmsDrop=40` (40: SIGMA's idle hand sits 21 below the camera at 29 ahead, the screen's bottom is 34 deg;
40 down puts hand, forearm and shoulder past 55 deg). Log: `first person requested: the arms sit 40 units low until it is
drawn`, then `first person back (...): the arms rise ... held them low N times meanwhile`. Deployed with the game closed
at 17:50 (`[HeadCameraWeapons] Enabled=1 AttacksOnly=1 AttackGrace=0.5`, `[FirstPersonCombo] Enabled=0`); unverified.

### 1.23.0 - `CameraBack` / `CameraUp`: the head camera stands where the first-person camera stands

1.22.0 verified by the curator ("this works great"); the one detail left: "the fov seems to change slightly between the
first person idle and the 3rd person animations". The trace says the frustum does not change (`frustumW=3.1284`,
worldFOV 100, fpFOV 100 in both states, `[cam]` tally over the run); what changes is the camera's place: `[campos]` on
every head-camera entry put it at fwd 16-33 / up 111-123 against the first-person camera's fwd 0 / up 130 (this
character; the Camera1st bone), i.e. IC stands the head camera at the eyes of a body leaning into its combat stance,
and a camera stepping 20 units forward reads as a zoom. `OffsetWeaponHeadCamera` (PlayerCharacter::Update, after the
entry-frame hold, before the near cap) moves the camera root `CameraBack` units back along the player's facing and
`CameraUp` up every frame the head camera asked for by `[HeadCameraWeapons]` is up (`g_wcHeadCamOurs`, cleared when
first person is seen), the entry-frame hold's own frame excepted. First pass `CameraBack=20 CameraUp=12` (ini only; no
rebuild to tune). The `[campos]` trace samples before the offset, so its numbers stay the raw IC placement. Deployed
with the game closed; unverified. Watch for: the player's own shoulders or hair entering the bottom of the view when
looking down (the camera now sits 20 units behind the eyes; the near plane is 15, the 4-unit cap applies only when IC's
rule leaves it above 4).

### 1.24.0 - `ChargeSpell` / `ChargeAfterLight`: first-person power attacks can charge

Curator on the 1.23.0 round: "the directional charge attacks aren't working" (and: "could it be our first person For
Honor conditions are affecting it?" - no: FHR's twins replace first-person clips only, and the Rage log shows the body
took the asked direction every time). Rage log 14:56-14:59: `$Charge_E` 17, tapped spells 54 (`$Bombarda` 42,
`$Glacius` 6, `$Verdimillious` 6), charge tags 0. Hogwarts' held branch (the `* Maxima` / `Deprimo` 0.37 s clips with
`MCO_ChargedAttack`, then the `Charge Loop *` folders) is gated on `HasMagicEffect Charge 0x871`, the self-effect
`$Charge_E` (spell 0x870, duration 0, taper 0.33 s) casts on frame 0 of a light attack. Third-person MCO turns a held
key into the power attack inside the light's window at once, so the effect is still there; the first-person graph
accepts the next input only inside its own clip's `AttackWinStart` (0.83 s), by which time it is gone, so the tapped
folder always won. `ChargeBeforePowerAttack` runs in the `NotifyAnimationGraph` hook (installed now whenever
`ChargeSpell` is set, not only for `[FirstPersonCombo]`): `attackStart` with a listed weapon drawn in first person or
under our head camera stamps the time; an `attackPowerStart*` within `ChargeAfterLight` s of it casts `ChargeSpell` on
the player through the instant caster BEFORE the event reaches the graphs, and logs whether the effect is already on
the player then. A power attack with no light attack before it stays the tapped spell, as in third person. Ini
`ChargeSpell=000870:Dovapotter.esp ChargeAfterLight=1.6`. Deployed 15:08 with the game closed; unverified. Log lines:
`attackPowerStart... 1.02 s after a light attack: the charge spell cast first (instant caster; its effect IS on the
player ...)` - if it says `is NOT yet`, the cast is asynchronous and the spell must go on the light attack instead.

### 1.25.0 - no zoom in a scripted head camera (2027-01-01, unverified in game)

Curator: "the camera changes zoom / fov when eating / other interactions", "that s what i want to stop". Debug trace 18:15-18:25
(12 head-camera entries, all from the tripwire scene, the same forced third person eating uses; no bite was traced): worldFOV
100 and frustumW 3.1284 never change. The camera's place does: 4-17 units ahead of and 4-8 below the first-person camera in
standing poses, different each time, so Zen.json's fixed `forward=-10` cannot cancel it. The frame that ends the head camera
(`cam=0`, IC mode 3) was drawn 32-56 units behind and 25 beside the player. `HeadCameraSteady=1` (`SteadyHeadCamera`, after
the camera update) keeps a scripted head camera on the first-person camera's spot and puts the end frame there too;
past `HeadCameraSteadyRange` (30) units it lets go linearly, gone at twice that (a kneel sits 70 away and keeps IC's place).
[HeadCameraWeapons]' own head camera keeps CameraBack / CameraUp and only gets the end frame. Debug=1 logs `[steady]`.

Open, same trace 18:24:48: scrolling out of first person draws FOV 100 -> 85, snaps back to 100 after 0.3 s, then eases to 85
again (a -15 modifier on top of CINEMACAM's own blend is dropped mid-way). Owner not identified.

### 1.26.0 - the body moves with the camera (2027-01-01, unverified in game)

1.25.0 failed in the curator's 19:00 recording: eating while walking showed the player's own neck and chest ahead of the view.
It moved the camera only, and a moving body's head leans ahead of the first-person spot, so the view sat behind the hidden
head. Now the third-person body gets the same vector (world transforms only, after `BSFadeNode::UpdateDownwardPass` like the
arms raise, undone before the next `PlayerCharacter::Update` because Improved Camera reads the head there), so camera and
body stand to each other as Improved Camera placed them. The spot starts from the last first-person frame's own offset (the
first-person camera was 13 units off a moving player) and glides to the player's position. `HeadCameraSteady=0` turns both off.
Debug=1: `[steady]` every 0.5 s; "body pass hits" 0 for the whole bite = the hook does not see the third-person root.

### 1.27.0 - the head camera keeps first person's FOV (2027-01-01, unverified in game)

Curator, eating cheese at 20:18 on 1.26.0: "eating zoomed me in again". Trace: the 1.26.0 position hold worked (weight 1, body pass
hits ~54 per s), but worldFOV went 100 -> 63.18 in the frame the SmoothCam API hold was taken and stayed (frustumW 1.6144),
again at the second hold of the same bite; 18:16:00 had 85, the other entries 100. So 1.25.0's "the FOV never changes" was
wrong. Which plugin writes the leftover value at the hand-off is not proven (Cinemacam logs taking its hands off at that
moment). `HeadCameraKeepFOV=1` writes the last first-person frame's worldFOV back after each update while the head camera is
up; the log says once per head camera what it corrected. At 20:18:23.749 the bite also dropped to plain third person for
0.5 s: zoomOffset stepped -0.28 -> -0.20 -> -0.09, which is what a wheel scroll does (inferred, no input logged); left alone.

**1.27.0 worked in the 20:38-21:06 session** (log: 114.82 and 99.92 put back to 100.00; frustum 3.1284 in both head cameras).

### 1.28.0 - first person stays zoomed in after a conversation (2027-01-01, FAILED in game, cause below was wrong: see 1.29.0)

Curator: "after talking to someone the camera in first person is zoomed in". Trace: a Cinematic Conversation Camera talk that ends into
first person leaves worldFOV at 100 but the frustum at 60.6 (21:05:28-34), then 84.4 (21:05:46-21:06:12), until a third-person view
has settled. 1.7.104: the world passes (ID 107123 +0xE4, 107139 +0x7CE) draw at base FOV ID 414942 + offset ID 415030;
the exe only reads the offset, so a plugin writes it. Likely Cinemacam (its own text: it glides the FOV out of that mod's conversations;
First Person Compatibility makes it leave first person alone), not proven. `ClearLeftoverFOVOffset=1`, in the ID 70643 detour: from the
start of a first-person view until those two calls have once asked for plain worldFOV, they get worldFOV; later offsets (sprint +8, aim)
pass. Log: `[LeftoverFOV] first person was about to be drawn at ...` with base and offset. The eased offset also explains the
third-person "zooms twice" on scrolling out (1.25.0's open item): worldFOV 114.8 with offset -14.8. Not touched.

### 1.29.0 - the same zoom, corrected after Cinemacam's write (2027-01-01, unverified in game)

1.28.0's guard never fired: the setter was asked for 100 and built 100. The frustum write watch (21:12:04, `[watch] frustum.right`)
names the writer: `Cinemacam.dll+B0165` and `+8C9EE`, from its camera hook, put the eased third-person width over the engine's
1.5642 on every first-person frame. ID 415030 (the engine's FOV offset) has nothing to do with it. `ClearLeftoverFOVOffset=1` now
runs after `PlayerCharacter::Update` and again in `HUDMenu::AdvanceMovie`: it scales `viewFrustum` back to worldFOV's width and updates
the camera root, from the start of a first-person view until a frame arrives right by itself (then sprint and aim changes pass).
Log: `[LeftoverFOV] first person was about to be drawn at ...` once per return, `over:` when Cinemacam lets go. A line with
`(HUDMenu::AdvanceMovie)` means something wrote again after the first correction. `[cam]` is read after the correction.

### 1.30.0 - Cinemacam's glides on an ultrawide screen (2027-01-01, unverified in game)

Curator: "something is still messing with cinemacam too". `Cinemacam.ini` had not changed since 18:26; the trace showed every glide
ending ~15 degrees too narrow and snapping back in one frame: first to third person 100 -> 84 -> 100 -> 75 (1.25.0's open "zooms twice"),
into a conversation 75 -> 31 -> 40, out of one 75 -> 61 -> 75. Cause, read in Cinemacam 3.0.2: +8C790 blends the frustum half-width from
the picture's real one (C * tan(FOV / 2), C = aspect / (16/9) = 1.3125 on 3360x1440) to plain tan(worldFOV / 2), and writes worldFOV back
as 2 * atan(width), hence "114.8" for 100. At 16:9 C is 1 and nothing shows; its other blend path (+6E7F1) multiplies by the factor.
`PatchCinemacamGlideFOV` redirects that function's tanf (+8C909) and atanf (+8CA38) calls, by signature, both or neither, to versions
using `g_widthPerTan`. `[Cinemacam] GlideWidthFactor=1`. Simulated against the trace: 100 -> 84.4 as shipped, 100 throughout patched.
Log: `[Cinemacam] patched Cinemacam.dll+8C909 and +8CA38`, then `first glide: width factor 1.3125`. Worth reporting to the author.
Left alone: first person widens by 8 degrees while sprinting (writer not identified; Cinemacam's own first-person sprint zoom is off).

### 1.31.0 - worldFOV itself left low after a conversation (2027-01-02, unverified in game)

Session 23:06-00:02 on 1.29.0: after every conversation first person was drawn at 100 except once (23:14:21), where worldFOV itself came
back as 75 and eased to 100 over 0.7 s. `ClearLeftoverFOV` now also puts worldFOV back, for the first 2 s of a first-person view, to the
value first person last rested at (30 still frames), when it is lower. Log: `[LeftoverFOV] first person came back with worldFOV ...`.

### Trace of the 1.30.0 session (2027-01-02, 00:02-01:29); 1.31.0 installed after it

45 first-to-third switches, none drawn too narrow (1.29.0: 23 of 24). First person came back narrow once (00:20:08, from a conversation:
worldFOV itself 50, eased to 100): the case 1.31.0 handles. Not yet confirmed by eye.
Seen, not touched: with the Blue Wand in third person, a dodge widens the drawn view from 85 to 126 and back over ~1 s, a sprint attack to
~155, while worldFOV stays near 85-90. It is not a glide (+8C790 writes worldFOV and the width together), and smaller swings of the same
kind (up to +15) are in the 1.27.0 log (20:06, 20:09). The larger size has no pre-1.30.0 wand-dodge trace to compare with. The Hogwarts
clips have no FOV annotation; their `$Dodge_E3` / `$Dodge_E` payloads cast self spells. Writer not identified: watch
`frustum.right` during a wand dodge before changing anything.
