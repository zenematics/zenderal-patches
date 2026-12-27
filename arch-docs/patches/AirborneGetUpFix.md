# AirborneGetUpFix

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `ZenAirborneGetUpFix.dll`
- **Block:** none

Enemies hit while flying as a ragdoll (Seismic Stomp + its SlowTime) froze mid-air: the engine sends `GetUpBegin` ~55 ms after the hit and the body turns animation-driven with no controller. Holds `GetUpBegin` until the pelvis has settled (1 s within 4 units, 8 s timeout, wall clock: `Actor::Update`'s float arg is 0). Refuses `stagger*`/`recoil*`/`bleedOutStart` while an actor (alive or dead, 1.1.1) is ragdolled or knocked down (a stagger pulls the graph out of ragdoll and pins the body). Verified in game (1.1.1, incl. dead skeletons). **1.2.0** (2026-11-01) also releases once the body has landed (24 units below its peak, then still for 0.4 s): the 1 s check held sliding bodies ~4 s on the ground, where Precision's swings pass over them (post-Seismic Stomp "no damage"). The loaded copy is Patch Collection's. **1.3.0**: the engine's hit processing (ID 38586) drops every hit on an actor in knock state `kQueued`, which the first hit on a flying ragdoll starts mid-air; the melee call (ID 38627 +0x4A8) now shows an alive ragdolled `kQueued` target as `kExplode` for that call (1.3.1 chains: another plugin already hooks that call). 1.2.0/1.3.1 unverified in game

- **Source:** `src/AirborneGetUpFix/` (SKSE plugin, CommonLibSSE-NG, Address Library; `build.cmd`)
- **Ships:** `SKSE/Plugins/ZenAirborneGetUpFix.dll`, deployed as the MO2 mod `Zenderal - Airborne Get-Up Fix`
- **Log:** `Documents/My Games/Skyrim Special Edition/SKSE/ZenAirborneGetUpFix.log` (this machine: under `OneDrive/Documents`)
- **Status:** built 2026-10-22. **Unverified in game.**

## The bug

An enemy thrown into the air (most often by Seismic Stomp, whose SlowTime keeps it airborne three times longer) and
hit while still flying froze mid-air, alive and rigid, and never came down or moved again. Seen on Lost One
skeletons and Wood Elementals; nothing in it is race-specific.

## Cause [verified with ZenRagdollTrace, 2026-10-22]

About 55 ms after a hit on a flying ragdoll, the engine sends **`GetUpBegin`** (knock state → `kQueued`), wherever the
body is. The behaviour graph's 0.5 s timer answers `GetUpStart`, and the body turns animation-driven (knock → `kGetUp`,
not ragdoll). With no ragdoll and no character controller nothing pulls it down, so it hangs. The get-up never
completes (no `GetUpEnd` / `AddCharacterControllerToWorld`), so the knock state stays `kGetUp` for good. The full
timeline is in [`CreatureRagdollFix.md`](CreatureRagdollFix.md#cause-found-with-zenragdolltrace-2026-10-22-2117-session-verified-from-the-runtime-log).
Behaviour-graph edits do not touch this; they were tried and reverted.

## Fix

Hooks on the `Character` vtable (non-player actors only): `Actor::Update` (vfunc 0xAD) and
`IAnimationGraphManagerHolder::NotifyAnimationGraph` (vtable [3], vfunc 1).

- Every actor in ragdoll state keeps a 1 s history of its pelvis bone's (`NPC Pelvis [Pelv]`) world z, built from
  `Update` deltas.
- A `GetUpBegin` that arrives while that history spans more than 4 units is **held**: it never reaches the graph,
  but the caller is told it was accepted, so the engine simply waits in `kQueued`.
- `Update` sends the held event once the body has settled (1 s within 4 units), or after 8 s.
- A held event is dropped if the actor dies or leaves ragdoll state by itself. Actors with no pelvis bone pass through.

Constants are in `main.cpp` (`kWindow`, `kSettleRange`, `kTimeout`).

## History

- **1.0.0 (2026-10-22):** timed the settle window and timeout by summing `Actor::Update`'s float argument. In game,
  the held `GetUpBegin` was **never released**: the Wood Elemental and Awoken Lost Archer were held, then lay on the
  ground ragdolled in knock state 5 (queued) for good. Their pelvis z was steady to 0.1 units for 10 s+, yet neither
  "settled" nor the 8 s timeout fired. So that argument is not a usable frame delta for these actors.
- **1.0.1:** wall clock (`steady_clock`) for the window and timeout. Logs `ragdoll tracked` (with the Update argument)
  so the log also shows whether `Update` runs at all.

- **1.0.1 in game (21:43):** the log showed `Update arg 0` for every actor, confirming the 1.0.0 bug. Releases now
  work: a Wood Elemental hit mid-air was held at pelvis z 1610, fell to 1397, then got `GetUpBegin` and completed its
  get-up (`GetUpEnd` + `AddCharacterControllerToWorld`). But an **Awoken Lost Archer** (human graph) still froze. It got
  **`staggerStart` 0.1 s after `Ragdoll`, and the graph accepted it**: it left the ragdoll state for the stagger state,
  turned animation-driven, and the still-ragdolled body hung at a fixed position (z 1528, pelvis ~1592) for 17 s+.
  The released `GetUpBegin` was then refused.
- **1.1.0:** while an actor is ragdolled or not in the normal knock state, events starting with `stagger`, `recoil` or
  `bleedOutStart` are refused (returned as not accepted, as the graph does for events it can't take). This also covers
  a stagger cutting a get-up short, the "stuck in `kGetUp`" case below. Logs each refusal, and warns if the graph
  refuses a released `GetUpBegin`.

- **1.1.0 in game (21:53):** both actors hit mid-air came down and finished their get-up. The Wood Elemental got up
  and fought (user-confirmed). For the Awoken Lost Archer (race `mihailancientskeletonrace` 79000800, display name "Imperial"; **draugr graph** via `DraugrSkeletonProject.hkx`, not the human one): held at pelvis z 1513, sent settled at 1395,
  `GetUpStart` 2 s later, then `GetUpEnd` + `AddCharacterControllerToWorld` 4.2 s after that, knock 0, and it moved off.
  Staggers were refused many times a second throughout its knock-6 get-up. The user saw it "land rigid, then float up
  with no real animation". Its pelvis lay still ~1.3 s, jumped 1397 → 1441 in 0.25 s, then rose to 1463 over 2.5 s
  (SlowTime still on). Open: whether a ground knockdown of the same actor (no hold) looks the same, i.e. whether the
  look comes from the get-up itself rather than this fix. **Skeletons do have get-up clips:**
  `CharacterSkeleton\Draugr_Skeleton.hkx` (rig `SkeletonS.HKX`, graph `DraugrBehavior.hkx`) lists `Animations\GetUpFaceDown`,
  `GetUpFaceUp`, `ResurrectFaceDown`, `ResurrectFaceUp` (shared with draugr). All four are in `Skyrim - Animations.bsa`
  (`meshes\actors\draugr\animations\`), and no mod overrides them (loose, OAR/DAR or BSA). The draugr get-up state also runs
  `hkbGetUpModifier` (1 s ragdoll-to-animation blend, `KeyframeLowerBody`), which SlowTime stretches to ~3 s real time.

- **1.1.1 (2026-10-23):** the refusal covers **dead** actors too. User report: Fleshless Lost Warriors and Archers
  still flew stiff after Seismic Stomp. Trace (session 2026-10-23 00:00): Fleshless Lost Archer `00051175` and Warrior
  `00051174` got `Ragdoll` already **dead** (killed by the stomp), then `staggerStart` 0.13 s / 0.08 s later. 1.1.0
  skipped dead actors (`!IsDead()`), so the graph took the stagger (`animDriven=true`) and the corpse hung at a fixed
  height (Archer z 934, Warrior z 831). Not the rig: both are on `mihailancientskeletonrace`, which uses the patched
  [`SkeletonRagdollFix`](SkeletonRagdollFix.md) rig. Side note: a dead Mihail skeleton's graph sent
  `AddCharacterControllerToWorld` every frame (~60/s) after `RagdollInstant`. Harmless so far, not investigated. **Verified in game 2026-10-23:** Fleshless Warriors/Archers no longer hang stiff after the stomp (user).

## Not covered

A get-up that starts on the ground but is interrupted (e.g. by a stagger) before its clip ends could still leave an
actor in `kGetUp` without a controller. Not seen in the log yet; check the trace if it happens.

## Verify

Run with `Zenderal - Ragdoll Trace` on. Expect `GetUpBegin held` / `GetUpBegin sent after … (settled)` lines in this
plugin's log. In the trace log, `GetUpStart` should come only once the pelvis z has stopped changing, followed by
`GetUpEnd` and `AddCharacterControllerToWorld`.

## 1.2.0 (2026-11-01): released once landed

Players reported that after Seismic Stomp, enemies took "next to no damage after the first hit". ZenRagdollTrace 1.2.0
measured a Highwayman:
- one sword hit landed while he was still flying (knock 1, full damage);
- he landed about 1 s after the stomp, but was held in knock state 5 for about 4 s more, because his body kept sliding
  slowly and the 1 s / 4-unit settle check failed;
- the curator kept swinging the whole time and no hit registered: Precision's swings are physical and pass over a
  body lying flat;
- hits landed again as soon as he started getting up (knock 6), at normal damage.

The damage itself was never reduced.

A held GetUpBegin is now also sent once the body has **landed**: its pelvis has dropped `kLandedDrop` 24 units below
the highest point seen since the hold began, and has then stayed within `kLandedRange` 6 units over `kLandedWindow`
400 ms. At the top of the arc there is no drop yet, so the short window cannot release a body mid-air, which was the
original bug. The 1 s / 4-unit rule and the 8 s timeout stay. The log says which rule released it (`settled`,
`landed`, `timeout`) and the peak.

The copy that loads is Patch Collection's (the standalone mod is disabled). Replaced; 1.1.1 kept in
`E:/Zenderal-backups/AirborneGetUpFix-1.1.1-2026-11-01`. Unverified in game.

## 1.3.0 (2026-11-01): melee hits reach actors queued to get up

The bear test showed that 1.2.0's cause was only part of it. A Young Black Bear (no human pelvis bone, so this plugin
never tracked it) was launched by Seismic Stomp and hit once mid-air (10.2 damage, knock 1). 56 ms later the engine
queued its get-up (`GetUpBegin`, knock 5) **while it was still flying**. It then stayed in knock 5 for 7 s
(SlowTime: the engine waits for the body to rest in game time). Precision registered six blade contacts in that time
(`Precision_HitR/B/L` sent to its graph), but none produced a hit event or damage. Hits landed again in knock 6.

**The gate is in the engine.** The hit processing, ID 38586 (called by `DealDamage` ID 38627, Precision's damage
call), starts with:

    mov eax, [rcx+0xC8]; and eax, 0xE000000; cmp eax, 0xA000000; je <return>

So it returns, with no damage and no hit event, when the target's knock state is `kQueued` (5). In vanilla that
window is a split second. Here it starts with the first hit on a flying body and lasts until the actor stands.

**Fix.** 1.3.0 hooks only the melee call, ID 38627 +0x4A8 → 38586 (checked: `E8`, target = 38586). For an alive,
ragdolled target in `kQueued`, it shows the knock state as `kExplode` (the flying state, in which hits worked) for
that one call, then restores `kQueued` unless the hit changed it. The 7 other callers of 38586 (projectiles and other
paths) are untouched. The first 50 uses are logged: "melee hit let through while queued to get up". Unverified in game.

**1.3.1 (same day).** 1.3.0 never installed. In game the log said "melee hit call not found": another plugin already
hooks that call (Precision doesn't; checked its `AttackHooks`), and 1.3.0 accepted only the game's own target. The
curator's bear test therefore still showed one mid-air hit (15.2), then 8 s of knock 5 with no damage. 1.3.1 chains
onto any `E8` call there (ours runs first, then whatever was there, which ends in 38586). It installs at `kPostLoad`,
after every plugin's load-time hooks, and logs which module the call led to. Unverified in game.
