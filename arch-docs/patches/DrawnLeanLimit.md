# DrawnLeanLimit → `ZenDrawnLeanLimit.dll`

## Current summary

- **Ships:** nothing. Inside the testing mod `Motion Matching Locomotion - Drawn Unlock (testing)` (Wabbajack-ignored), next to
  [`ArmedLocomotionUnlock`](ArmedLocomotionUnlock.md).
- **Block:** none

**0.1.0 (2027-01-01):** caps how far the player bends over while moving with a weapon drawn (third person). **Builds; 1815 poses
recorded in game pass the offline test. The curator confirmed the sprint lean in game.** Parked 2027-01-01 with the rest of the motion matching test.

## Why

With weapons-drawn motion matching the curator found some sprints bent too far forward. Motion Matching's verbose log (positions
of 15 bones per pose) shows why: its output carries the weapon clip's own lean (`MT_SprintForwardSword`, ~43 degrees) on top of
its clips' lean. Hip-to-neck angle from upright, forward, median (max):

| Clip | His clip | Weapon clip | In game |
|---|---|---|---|
| `sprint_loop_f` | 18 (23) | 43 (60) | 41 (60) |
| `transition_run_to_sprint_rfoot` | 33 (45) | 46 (62) | 62 (76) |
| `sprint_turn_090_l_lfoot` | 32 (46) | 42 (59) | 57 (84) |

## How it works

- Hook as in [`DrawnSmoothing`](DrawnSmoothing.md): the callers of AE ID 63581. Motion Matching writes its pose at 63566+0x26 and
  63568+0x33C, right before the calls patched here (+0x35, +0x34B), so the limit sees the finished pose.
- Lean up to `StartAt` (25) is untouched; above it eases toward `Max` (40). The three spine bones share the correction. Hips and
  legs never move; arms and head follow the chest.
- Off while attacking, blocking, dodging, sneaking, staggered, mounted, swimming, `bAnimationDriven`, or in first person.
- `ZenDrawnLeanLimit.ini` is re-read while the game runs. `tools/lean-test.cpp` checks the math against a verbose log.
