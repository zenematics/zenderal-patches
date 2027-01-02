# DrawnSmoothing → `ZenDrawnSmoothing.dll`

## Current summary

- **Ships:** nothing yet. Testing mod `Zenderal - Drawn Smoothing (testing)` (`ZenDrawnSmoothing.dll` + `.ini`), Wabbajack-ignored.
- **Block:** none

**0.1.0 (2027-01-01):** eases the player's third-person pose through starts, stops, sprint/sneak changes and sharp turns while a
weapon is drawn. Works on whatever animations play (Smooth Moveset, stances). **Builds and passes its offline filter test;
runs in game (log 2027-01-01 14:07: hook reached, 1572 poses, lag up to 38.6 degrees); the curator found it unnoticeable at normal values and horrible exaggerated.** Superseded by
[`ArmedLocomotionUnlock`](ArmedLocomotionUnlock.md), which is what the curator actually wanted.

It is not motion matching: no new footwork, only softer changes between the clips the list already has.

## Why

The curator liked Motion Matching Locomotion (Nexus 201770) and asked for it with weapons drawn. Its installed resource pack
has 1238 clips, all of family `Unarmed`, and at the time its permissions seemed to forbid any modification (wrong: the author allows code changes). This is our own code; it uses nothing of
that mod and does not need it.

**Lean is left out on purpose:** True Directional Movement already leans the player (`[Leaning] bEnableLeaning = 1`).

## How it works

- **Movement side** (`PlayerCharacter::Update`): reads the graph's `Speed` / `Direction`, the body's yaw and the sprint/sneak
  flags. A change kicks an envelope: full strength in 0.05 s, `Hold`, then `Fade` to 0. Steady movement is never altered.
- **Pose side:** each eased bone follows its own animation with a half-life (`Arms`, `Torso`, `Legs`) times that strength.
  The root, fingers, weapon/shield/quiver nodes and the camera are never touched.
- **Off** (gone in 0.06 s): first person, not drawn, attacking or drawing a bow, blocking, casting, staggered, dodging, any
  `bAnimationDriven` state, jumping, swimming, mounted, killmove, ragdoll. NPCs are never touched.

## The hook (1.7.104, read from the exe)

`BShkbAnimationGraph` function **AE ID 63581** `(graph, uint16 numBones)` takes the pose the behaviour graph just generated
(`generatorOutputs[0]` = graph+0x220, track 2), runs foot IK (58423) and copies it to `poseLocal`; 63856 then writes the nodes.
With a ragdoll in the world it returns early and the driver (vtable slot 2, ID 63621) reads the same `generatorOutputs[0]`.
So the pose is eased in place just before the call, ahead of foot IK, for both paths.

Call sites patched: `63566+0x35`, `63568+0x34B`, `63589+0x8A`. A fourth, `63563+0x25E`, is the graph's first pose and is left alone.
If a site holds no call, nothing is hooked and the log says so.

CommonLib's `hkbBehaviorGraph::Generate(context)` is missing parameters: the vtable slot really takes
`(this, context, childOutputs, output)` and only copies a child's output, so it is not a usable hook for the whole pose.

## Build and test

`.\build.cmd` in `src/DrawnSmoothing`, then `build\FilterTest.exe` (a 60-degree snap at 30, 60 and 144 fps: softened, ends exactly
on the animation, off within 0.1 s of an attack).

## In-game checks

1. Log `My Games\Skyrim Special Edition\SKSE\ZenDrawnSmoothing.log`: `pose and player update hooked`, then `skeleton: N bones, M eased`.
   With `Trace=1`, start/stop/turn lines whose `poses` number climbs; if it stays 0 the hook is not reached.
2. Third person, weapon drawn: start, stop, reverse, circle. Compare with `Enabled=0` (the ini reloads within a second).
3. Feet sliding: lower `Legs`. Two-handers and bows: hands must stay on the weapon.
4. Attack straight out of a run, block, dodge: timing must feel unchanged.
