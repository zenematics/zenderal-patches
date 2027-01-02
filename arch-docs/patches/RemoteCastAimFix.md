# RemoteCastAimFix → `ZenRemoteCastAim.dll`

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `ZenRemoteCastAim.dll`
- **Block:** none

**1.2.0 (2027-01-01):** two jobs. (1) While TDM's target lock is on, channeled beams, flames and cones aim at the locked target instead of the crosshair. (2) The remote-cast fix below, whose hook was in the wrong order until 1.2.0. Deployed to Patch Collection 2027-01-01. **Unverified in game.**

Smite/Wrath of the Heavens sky beams strike around the target again: Hit Where You Aim re-aimed every player-shooter projectile at the crosshair, incl. `RemoteCast`s blaming the player from a marker. It chains onto HWYA's `ProjectileInitHook` (call ID 44222 +0x78A, at kInputLoaded): HWYA writes back the pre-init angle of every player-shooter projectile, undoing the init's aim at the RemoteCast target. Spell projectiles starting > 64 units from every player magic node/head get only the game's ID 44184. 1.0.0 hooked the launch-angle call and logged nothing. Unverified in game

**Ships:** one SKSE plugin, in `Zenderal - Patch Collection`. No plugin file, no edits to Hit Where You
Aim. Source `src/RemoteCastAimFix/`, built with its `build.cmd` (shares the CommonLibSSE-NG clone in `lib/`).

## Problem (2026-10-29)

After [Hit Where You Aim](ThirdPersonSpellAim.md) went in, Prophecy's **Smite** beams of light no longer struck
the enemies around its target. The curator confirmed on 2026-10-30 that the beams still fire but are misplaced,
and that HWYA is what misplaces them.

## Cause

Smite places Holy Templar's `ZP_Holy_LightshaftActivator_Player 000A46`. The activator's
`_LIP_LightshaftSkyboltActivatorScript` (read from its bytecode with `tools/pexdis.py`) does three things:

1. Places 9 markers scattered up to 512 units around the target.
2. Places a spawner 80 units above the target.
3. Because `IsPlayerCast` is on, fires `ZP_Holy_LightshaftScatterProjSpell 000A39` (a Cone projectile) from
   the spawner at each marker, with `LightshaftSpell.RemoteCast(Spawner, Game.GetPlayer(), marker)`.

The player is the blamed actor, so the projectile's shooter is the player. Wrath of the Heavens (`000A44`)
fires its sky-bolts the same way.

HWYA has four projectile hooks (`Hooks.h`). The one that moves these beams is `ProjectileInitHook`. On
1.7.104 it sits on the call at ID 44222 +0x78A, to the projectile's initialisation (ID 44184). For every
projectile whose shooter is the player, it saves `data.angle` before that call and writes it back after.
Its source comment says this is because "TDM overrides the data here". A remote cast's projectile turns
toward its target during that initialisation, so the write-back threw away the aim at the scattered markers.

## Fix

At `kInputLoaded` (since 1.2.0), after HWYA has written its hook at `kPostPostLoad`, the plugin writes its own call at the
same site and keeps HWYA's as the next one. A projectile is treated as a remote spell when all of these hold:

- its shooter is the player;
- it has a spell and no weapon or ammo source;
- it starts more than 64 units from every player magic node (left, right, other, instant) and from the
  head in both 3D trees.

Such a projectile gets only the game's own initialisation, as before HWYA. Everything else goes through
HWYA as before.

The first 30 remote projectiles are logged to `ZenRemoteCastAim.log`, each with its kept angle and the angle
HWYA would have written back. The load line says whether the call led to HWYA or to the game's own function.

## Lock-on for channeled spells (1.2.0, 2027-01-01)

Curator: "locking on isn't working for channeled spells".

A beam or flame that stays alive is turned to its shooter's aim every frame. The beam update (ID 43749) and the
flame update (ID 43894) each call the yaw setter (ID 44173) and then the pitch setter (ID 44174).

- **TDM** (2.3.1 source) aims arrows and missiles at the locked target, and a beam once at launch. It never aims a
  flame or cone.
- **HWYA 1.1.2** replaces those four setter calls and always aims at the crosshair. It has no TDM check.
- During a lock the crosshair is not on the target: TDM offsets the camera's pitch, and `Settings` runs
  `uTargetLockMode = 1` (relaxed), so the camera can drift further.

Of the list's 229 aimed concentration effects with a projectile record, 91 use Flame, 66 Beam, 47 Missile and 5
Cone (20 not in `reference/`).

While TDM's API says a lock is on, the four calls (beam +0x1B6/+0x1C9, flame +0x133/+0x146) get the angles from the
casting hand's magic node to the target's torso node, through the game's own setters, and HWYA is skipped. A
channeled beam, flame or cone also launches at those angles. Without a lock, everything goes through HWYA as before.

- Only projectiles that start at the player; remote casts are left alone.
- TDM's API does not give the chosen target point, so on a creature with several (dragons) the spell goes to the torso.
- Not covered: channels with no projectile aim (self, touch, target-actor).
- HWYA 1.4+ stands aside during a lock for these spells. That alone leaves the game's own aim, which runs parallel
  from the hand. Its `Install()` no longer lists `ProjectileInitHook`, so recheck this plugin after any HWYA update.

## History

**1.1.0 (2026-10-30)** hooked at `kPostLoad`. HWYA 1.1.2 installs its init hook at `kPostPostLoad`, so HWYA ended
up outside and wrote its angle back over the remote casts too; the "another hook" in the log was TDM's. The
remote-cast fix therefore most likely never worked. 1.2.0 installs at `kInputLoaded`.


**1.0.0 (2026-10-29)** hooked HWYA's `PlayerProjectileCalculateLaunchAngleHook` instead, at the
launch-angle call ID 44200 +0x201. In game it logged no remote launches: the game makes that call only for
auto-aimed launches. The beams stayed misplaced.

## Status

1.2.0 built and deployed 2027-01-01 (1.1.0 in `E:/Zenderal-backups/2027-01-01-remote-cast-aim-1.1.0/`).
**Unverified in game.** Lock on and channel a flame and a beam in both views; the log should show five hooks leading to
HWYA and one `lock-on beam/flame` line per cast. Also check that Smite's beams strike around the target, that the
log lists them, and that third-person Consecrate Dead still hits the corpse under the crosshair.
