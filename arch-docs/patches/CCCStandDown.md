# CCCStandDown

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `ZenCCCStandDown.dll`
- **Block:** none

CCC stays out of memory scenes (player shrunk/child race/faded: MQP01 Daddy, MQP03 vision) and, since 1.1.0, the whole prologue before character creation (MQP01, MQP02 < stage 17: Sirius) by holding SmoothCam's camera, which CCC then declines to take; 1.2.0 also culls the player's body meshes in first person until the race menu closes (placeholder male body; toggling IC's `bEnableBody` live left the body running ahead of the camera, never do that; 1.2.2: CommonLib's `TESQuest::IsRunning()` is true for never-started quests, so running = `IsEnabled() && !IsStopping()`). Live copy in Patch Collection. Verified in game (1.2.2, 2026-11-12). **1.3.0 (2026-12-07):** the prologue was forced into third person on the ship before the race menu (placeholder male seen; the POV key "deletes the head"; Skycap + curator) and the race menu hands back a third-person camera: before chargen (no menu open) and once at its end, a third-person camera goes back to first person, every engine camera change logged (`Prologue: engine camera state`); Immersive Equipping Animations' `EnableAnimation 806`/`F_EnableAnimation D71` held at 0 before chargen (its dressing animation forced third person once), 1 after; the main cause was IC itself (ZenICSheatheFix 1.11.0). **1.4.0:** the race menu opened in the cabin corner (wake-up marker `0775F8`, clips without root motion), so the player is set down on SureAI's `PlayerMoveToMarker 0775F2` at MQP02 stage 7 while the wake-up holds the screen black (`ChargenSpot=1`; doing it on the race menu never ran: PlayerCharacter::Update is paused there); **1.4.1**: 1.4.0's `SetPosition` left the character controller in the corner (race menu closed at (300, -271), back near it), so a real `MoveTo` onto the marker, re-done up to 3 times if the player drifts > 30 units before stage 15; unverified; OPEN: from Sirius's pre-fight line to the charge camera inside the player's back = engine first person with IC in Animation state mode 3 drawing the body around it, fixed by ZenICSheatheFix 1.12.0. Unverified in game

- **Source:** `src/CCCStandDown/` (C++ in `src/`, build with `build.cmd`; `SmoothCamAPI.h` is
  SmoothCam's public modder header, copied as its comment asks)
- **Ships:** *(no plugin — `SKSE/Plugins/ZenCCCStandDown.dll` + `ZenCCCStandDown.ini`)*; the live copy
  is in `Zenderal - Patch Collection` (deploy rebuilds there)
- **FormID block:** _(none)_

## What it does

Cinematic Conversation Camera (CCC, `SceneDirector.dll` 1.5.0) stays out of Enderal's first-person
memory scenes. The game's own first-person dialogue camera is used while the player is:

- **shrunk to a child.** The ref scale is below `ScaleBelowPct` (90).
- **a child race.** `ChildRace=1`.
- **hidden or faded.** The alpha is below `AlphaBelowPct` (99).
- **in the prologue before character creation** (1.1.0, `BeforeChargen=1`). That is MQP01 running, or MQP02
  ("A New Life", the ship with Sirius) running below stage 17.

CCC works normally again on the next frame after none of these is true.

Before character creation it also **hides the player's body meshes in first person**
(`HideBodyBeforeChargen=1`). Improved Camera draws the body there, and until the race menu that body is
Enderal's placeholder male.

## Why

The report (2026-10-18): the cinematic camera breaks in the intro, when the player is a child talking
to Daddy. It is likely to break wherever the player is a child or has no body.

**The intro scene is MQP01 "A Summer's Day"** **[verified]**. CCC's `SceneDirector.log` filmed it as
two ordinary conversations with `Daddy [00046F93]`. Its voice files are
`VT_Father\MQP01_MQP01_D1_*`, and the log ends with "Returned the player to first person".
`_00E_MQP01_Functions.SetUpScene()` does not use a child race. It **shrinks the adult player**
(`PlayerREF.SetScale(0.85)`), then calls `Game.ForceFirstPerson()` and
`DisablePlayerControls(..., abCamSwitch = true, ...)`. `PlayIntroAndMovePlayerToShip()` restores the
scale to 1. So the scene is built for first person. A third-person crew camera shows a shrunken
adult in a child's memory.

**Bodyless scenes** come from `SetAlpha` on the player (grep of `ScriptsEnderal.zip`'s source):

| Alpha | Script |
|---|---|
| 0 | `_00E_MQP03_Functions.MovePlayerToStart` (near-death vision / class menu origin) |
| 0 | `_00E_MQ00TempelKonstruktTriggBoxB` |
| 0 | `_00E_A0_MyradFlightControlQuest` |
| 0.1 | `_00E_QuestFunctions` (line 741) |
| 0.5 | `_00E_MQ07a_Functions`, `_00E_FS_NQ03_Functions` |

The only `SetRace(NordRaceChild)` in Enderal's source is `_00E_MQ00_TrigBox00Script`. It is a
developer test box (its message box reads "Yippee, jetzt bin ich Jorle Rostlöffel!"). The child-race
check is kept as a cheap guard for any mod that does the same.

### 1.1.0: Sirius and the placeholder body (2026-11-12)

The curator's report: CCC still filmed the talk with Sirius in the intro, and the camera showed a male
body. Sirius is MQP02 `003158`, on the ship (`MQP02StartShip 046ECC`). There the player is a normal-sized,
visible adult, so none of 1.0's checks fired. Character creation is `_00E_MQP02_Functions.StartCharacterGeneration()`
(`Game.ShowRaceMenu()`, then `GoToState("Chargen")`). That state's `OnUpdate` calls `SetStage(17)` once
no menu is open. So "before character creation" = MQP01 running, or MQP02 running below 17. A Skip
the Prologue start runs neither. The Daddy scene was confirmed held off in the 2026-11-12 `SceneDirector.log`
(`SmoothCam camera already held by another plugin (owner 159); not staging this conversation`). The Sirius
lines had already rotated out of both kept logs.

**Body, first try (1.1.0, failed):** this version wrote 0 to IC's `bEnableBody`. IC's General settings
block is `*(DLLMAIN::Plugin singleton + 0x1A8)`, getter at RVA `0x2570`, byte 0. The curator found the
first-person body then **ran ahead of the camera**. With the flag off, IC stopped putting the camera at
the head, but it went on drawing the body it had already un-culled. **Do not toggle IC's body setting
live.**

**1.2.1, the end condition:** 1.2.0 counted "MQP01 running" as before character creation, but **Enderal
never stops MQP01**. The SmoothCam hold and the body hiding therefore stayed on for the whole game: the
log showed one `Holding …` and no release. Now character creation counts as done for good once MQP02
reaches stage 17, MQP02 finishes, or MQP03 `07B1E5` has started. Before that, it is MQP02 running, or
MQP01 running while MQP02 hasn't started.

**1.2.2, the real cause of both:** CommonLibSSE-NG's `TESQuest::IsRunning()` is only `!IsStopping() &&
!promoteTask`. It never checks that the quest was started (`kEnabled`), so **every never-started quest
reads as running**. That is why MQP01 "ran" all game in 1.2.0, and MQP03 "ran" from the intro in 1.2.1, so
the body showed at once. Now running = `IsEnabled() && !IsStopping()` (Papyrus's sense). The 1.2.1 note
above, that "Enderal never stops MQP01", was a wrong diagnosis caused by this. **Never use CommonLib's
`IsRunning()` alone.**

**Body, 1.2.0:** while the camera is first person and before character creation, every `BSGeometry`
under the player's third-person root gets `SetAppCulled(true)`. This is re-applied every frame, in case
IC un-culls its parts. Only the meshes this plugin culled are shown again afterwards. The skeleton still
animates, so IC's head camera doesn't move. The race menu is a third-person camera, so the body shows
there.

### 1.3.0: the prologue stays in first person (2026-12-07)

**The report.** Skycap (newest list, IC 2.0.0.2326 + ZenICSheatheFix 1.10.0) was stuck in third person on the ship,
and the first-person key "just zooms in slightly and deletes the head model". The curator reproduced it: the camera
is forced to third person on the ship **before** the race menu, so the player sees Enderal's placeholder male before
making a character.

**What the trace showed.** The curator's run had `ZenICSheatheFix` `Debug=1`.
- That trace runs from `HUDMenu::AdvanceMovie`, and it logged nothing at all from 10:14:48 (the end of the Daddy
  memory) to 10:18:33. It is blind on the ship.
- Its one clear finding: on the first frame after the race menu closed, the engine camera was 9 (third person).
  Improved Camera then entered its head camera (`ThirdPerson(9) icMode=2`, with IC's `tp` flag still 1 from an
  Animation state) and fell to plain third person (`Animation(13) icMode=3`) for the rest of the talk with Sirius.
- The headless look on the POV key fits IC's head camera, but the press itself was not traced.
- **What forces third person before the menu is not known yet.**

**The fix, which is also a trace.** The check runs in `PlayerCharacter::Update`, which does run on the ship.
- Before character creation, every change of the engine camera state is logged:
  `Prologue: engine camera state A -> B`.
- While the game runs with no menu open, a third-person camera is put back in first person, and each time is logged:
  `Before character creation: the camera was in third person, back to first person (#n)`.
- When character creation ends in a session that saw the prologue, the same is done once more
  (`Character creation done: ...`).
- Ini key: `FirstPersonInPrologue=1`.
- If the count climbs every frame, something re-forces third person each frame; find it before shipping.

**The cause (second run, 10:39:58).** On the ship the new log showed `engine camera state 0 -> 9`, and the
first-person switch was undone every frame for about 10 s. ZenICSheatheFix's hook caught a `ForceThirdPerson` call,
then IC locked to third person (`lock=9`). The curator's screenshot shows a headless body with the camera behind it,
during Captain Rocio's lines: IC's head camera inside a forced third person.

The caller is **Immersive Equipping Animations**. It wins over Helmet Toggle 2's copy of the same script.
- Its player alias `IDA_Dress_Ref_AliasScript` (`OnObjectEquipped`) reads `i1stPerson` and calls
  `Game.ForceThirdPerson()` to show its dressing animation. It later switches back with `ForceFirstPerson`.
- The ship scene dresses the placeholder, which triggers it.
- None of Enderal's prologue scripts call `ForceThirdPerson`. Grep of the list's `.pex` files: also Eating
  Animations, Immersive Interactions and Helmet Toggle 2's copy.

**The fix.** The plugin's two switches, `EnableAnimation 000806` and `F_EnableAnimation 000D71`, are held at 0
before character creation. Both are set back to 1, the plugin's default, when character creation ends in a session
that saw the prologue. This is logged as `Immersive Equipping Animations ... off/back on`.
- Limitation: a player who turned the mod off in its MCM before character creation gets it back on.
- The first-person switch above stays as a backstop.

**Third run (10:52), and the per-frame switch removed.**
- Immersive Equipping Animations stayed off: no `ForceThirdPerson` call reached IC's hook.
- The engine still went to third person as the ship loaded (10:52:31.98) and stayed there until 10:52:42 with no
  script call. That window is Enderal's wake-up, `WakeUp()`: `PlayIdle(TG05_Knockout)`, then `TG05_GetUp`.
- The engine plays a player idle in third person, and `ThirdPersonBody=0` keeps IC's head camera out of it.
- The per-frame switch back to first person never stuck (#600 in 10 s). It broke the get-up, so the race menu opened
  with the player still lying in the wall (curator's screenshot). **It is removed.**
- Kept: the camera-change log, the Immersive Equipping Animations switch, and the one switch to first person when
  the race menu closes.

**Unverified in game.**

### 1.4.0: where the race menu opens, and the camera before the ship fight (2026-12-07)

**Race menu placement.** The curator: the race menu "pushes the player into the wall"; it is the placement, not an
animation. `WakeUp()` moves the player to `MQP02_D0_PlayerStartMarker 0775F8`, which stands in the cabin's corner.
- Neither wake-up clip moves the root. In `animationdatasinglefile.txt`, `TG05_KnockOut` and `TG05_GetUp` (clips 842
  and 841) have translation 0 0 0.
- So the race menu opens on that marker, with the character's back against both walls (11:35 screenshot).
- A RaySense wall lean was suspected first and ruled out: neither wall-lean mod is installed any more.

The fix: on the first frame the race menu is open before character creation, a player still within 60 units of that
marker is set down on SureAI's unused `PlayerMoveToMarker 0775F2`.
- That marker is 73 units out into the room, toward Sirius.
- The player keeps their own height and heading. This happens once per session.
- Ini key `ChargenSpot=1`. The log line is `Race menu opened in the cabin corner ...; set down at PlayerMoveToMarker`.
- **Rebuilt the same day:** the first build waited for the race menu to open. That never ran, because
  `PlayerCharacter::Update` is not called while the race menu pauses the game (12:01 log: no line).
  - The move now happens at MQP02 stage 7, inside `WakeUp()`, as soon as the player stands on the corner marker.
    The screen is held black then (`FadeToBlackHOLDIMod`), so the move is never seen.
  - Log: `Wake-up (screen black): ... set down at PlayerMoveToMarker`, and on closing the race menu
    `Character creation done; player at (...)`.
  - Unverified in game.

**"Third person again just before the fight with the two ship mates": not the mouse wheel.** A first reading
blamed the wheel: Immersive Interactions' key log has wheel events (`KeyPressed=265/264`) at 11:36:11 and 11:36:48–51.
The curator corrected it, and the evidence agrees: those are the curator changing the view *after* it went wrong. The
11:36:48 wheel-downs changed nothing, because player controls were disabled.

What the 11:36:57 instant replay shows, frame by frame:
- **Up to 11:36:43:** first person, crouched beside Sirius.
- **From Sirius's line ("Oh shit, they don't leave us any choice!", scene `MQP02_SC3_RiqAndSebald02 0775FC` phase 7):**
  the view sits just behind the player's own head, with the hair and an outstretched arm filling the foreground, until
  the charge.
- **11:36:55:** first person again, fists drawn (`StartCombatMusic` calls `DrawWeapon`).

It is a real third person, with the camera clipping into the player's back and head (curator). Earlier readings
in this section were wrong. Both traces were blind in that window:
- `ZenICSheatheFix`'s camera trace and its watch flush ran from `HUDMenu::AdvanceMovie`, which was not called from
  11:36:14 to 11:36:54.
- Its hardware watch only reaches threads that existed when it was armed.
- This plugin logged camera changes only before character creation.

**Next run (1.4.0 here + ZenICSheatheFix 1.11.1):**
- Every engine camera change while MQP02 runs is logged, with the stage, sneaking, weapon state, controls and open
  menus.
- ZenICSheatheFix's trace and watch flush run from `PlayerCharacter::Update`, and the watch re-arms every 5 s.
- The next `[watch] camera -> THIRD PERSON` line should name the caller.

**The 12:01 run settled it (ZenICSheatheFix 1.11.1 trace).**
- From 12:07:18.9 to 12:07:29.9 the engine camera stayed first person (`cam=0`, no switch logged here).
- Improved Camera sat in its **Animation** state with **mode 3**, meaning not in control.
- The engine's own first-person camera then stands at eye height over the player's origin
  (`[campos] fwd=0 right=0 up=86`). IC keeps drawing the animated third-person body around it, so the view clips
  through the back and head.
- Fix in ZenICSheatheFix 1.12.0 (`HideBodyWhenNotInControl`). The two engine switches to third person in that run
  (12:06:05 and 12:07:55) were Cinematic Conversation Camera filming dialogue, with the Dialogue Menu open.

Scene facts:
- Sirius's line is phase 7 of `0775FC`.
- Phase 9 runs `DisableBlockade` (EnablePlayerControls) and `StartCombatMusic` (UnequipSpell ×2, `DrawWeapon`).
- Phase 10 runs `StartActualCombat` (the charge).
- The player is not an actor in the scene.
- Not fixed yet.

## How it works

**CCC already has a "stand down" path, so nothing in CCC is patched** **[upstream: github.com/fatalCMD/ccc
at `5927e40`]**. Before it stages a conversation, and again on every restage, resume and
visibility recovery, `SD::Compat::SmoothCam::Acquire()` asks SmoothCam for camera control
(`src/Compat/SmoothCam.cpp`). On `AlreadyTaken` it logs "SmoothCam camera already held by another
plugin …; not staging this conversation." and returns false. `Director::Open` then gives up
("Filming declined; the camera was not available."). The list's CCC goes through SmoothCam: the log
reads "SmoothCam interface obtained (V2)" and "SmoothCam camera control acquired" for every
conversation **[verified, SceneDirector.log 2026-10-18]**.

The DLL hooks `PlayerCharacter::Update` (vfunc `0xAD`, main thread). SmoothCam answers `BadThread` off
it, and CCC makes its own requests from there. While a condition holds, it calls
`RequestCameraControl`. When the condition ends, it calls `ReleaseCameraControl`. If CCC is already
filming when a scene hides the player, the request gets `AlreadyTaken`. It is retried every 250 ms
until CCC lets go at the end of that conversation. The interface is requested as V2 at
`kPostPostLoad`, the same version CCC uses.

Side effect: while it holds the camera, SmoothCam itself stands aside, so any third-person moment in
those scenes uses the vanilla camera. Every scene above forces first person, where SmoothCam does
nothing anyway.

**Limitation:** without SmoothCam, CCC takes the camera directly ("SmoothCam not present; taking the
camera directly"), and this plugin can do nothing. Its log says so at startup.

## Status

**1.2.2 verified in game 2026-11-12** by the curator: CCC stays out of the Sirius talk, and the first-person
body is hidden through the prologue and shows again after character creation. To re-check, `ZenCCCStandDown.log`
should show `Holding SmoothCam's camera (MQP02 stage …)`, `Player body hidden before character creation (N
meshes)` and, after the race menu, `Player body shown again`.

**Verified in game 2026-10-18:** in a new game, the MQP01 talks with Daddy stayed in the first-person
dialogue camera. The MQP03 and alpha scenes have not been checked separately.

To re-check after a CCC or SmoothCam update, look for:

- `ZenCCCStandDown.log` (My Games\Skyrim Special Edition\SKSE): `Holding SmoothCam's camera (player
  scale 0.85)` when the memory begins, and `Released …` when you wake on the ship.
- `SceneDirector.log`: `not staging this conversation` for each talk with Daddy, in place of `SmoothCam
  camera control acquired`.

## 1.4.1 (2026-12-07): MoveTo instead of SetPosition

Test of 1.4.0 (curator, 12:55): still half in the wall. The log shows the move ran (`Wake-up (screen black): player
on the corner marker at (319.2, -282.7, 152.7), set down at PlayerMoveToMarker (279.2, -228.5)`), but character
creation ended with the player at (300.1, -271.3), back next to the corner. No SureAI script or package moves the
player in between (`WakeUp()`, `StartCharacterGeneration()`, scene `MQP02_SC1_PlayerWaksUp 0AECBD` packages only
Sirius). `TESObjectREFR::SetPosition` moves the reference and its 3D but not the character controller, which
stayed in the corner and took the body back with it. 1.4.1 uses `MoveTo(spot)` (what `WakeUp` itself does), logs
the position right after, and from stage 7 to 15 moves the player back if they drift over 30 units off the
marker (at most 3 times, each logged with the stage). Unverified in game.
