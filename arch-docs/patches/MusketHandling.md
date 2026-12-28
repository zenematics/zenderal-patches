# MusketHandling

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `ZenMusketHandling.dll`
- **Block:** none

Muskets slower to use, bows untouched: TK Dodge's `TKDodge*` events dropped for 2.3 s after a musket shot and for as long as the musket is still firing/reloading (cap 5 s) — the list's TK ini allows attack-cancel dodges, so fire → dodge → fire skipped the reload; aiming a musket costs 35 SpeedMult. "Musket" = crossbow-type WEAP from `OrdoLegionisMuskets.esp` (ini). **1.2.0 (2026-11-03): reload on demand** — a shot empties the musket and the next attack press plays the reload (`crossbowAttackStart` dropped, `reloadStart` sent; loaded on `reloadStop`), because the ramrod reload's shot clips no longer reload and the engine fires an unloaded musket (traced). The live copy is Patch Collection's. Reload on demand verified in game 2026-11-03; dodge lock/aim slowdown unverified. **1.3.0 (2026-11-03):** every musket put away empty stays empty (by form, counted; co-save `EMPT` v2) — 1.2.0 kept only the last one, so swapping two muskets skipped reloads; the Flintlock script does the same for pistols. Verified in game 2026-11-03. **1.4.0 (2026-11-11), not about muskets:** hooks the `Character` graph event sink and answers an NPC's `BeginCastLeft/Right` with the aimed cast + release when `fZenPistolReloadL/R` is set: Papyrus's own events reached an NPC's graph before it took the `bWantCast` edge (traced, ZenPistolNPCTrace), so enemy pistol reloads were refused (`[Pistols] NpcReloadCast`); 1.4.1 clears the request as it answers (once per reload). Verified in game that every enemy reload starts (ninth test). **1.6.0 (2026-11-20): `[Aim] NoPenaltyPerk` (Prophecy's Run and Gun `000818`) exempts the player from the aim slowdown**; unverified. **1.8.0 (2026-12-06), the gun points at the crosshair** (curator: the dot stays put, the gun moves onto it): each frame after `PlayerCharacter::Update` (main thread), 1P muskets at the eye get their ADS eye line laid on the camera's ray by moving the 1P `NPC Spine2` rigidly (`Camera1st` hangs off `NPC Root`, the arms off the spine, so walk-clip spine motion swung the scope ~6° round the dot); pistols (both views) and 3P muskets are turned (upper arm / Spine2) to point at what the crosshair's ray meets; held by aim state alone, blended 0.15 s, `[GunAim]` keys (**1.8.1: 1.8.0 faded the correction by the pose's error, which made the musket flicker in both views; 3P aim point >= 400 past the pivot, else the turn fell short; **1.8.2: the aimed gun smeared in every frame-generated frame: our `Update` can be the frame's first and then copies the UNCORRECTED pose into `previousWorld` (motion vectors; `UpdateWorldData` ID 70539 copies once per `Renderer::End` frame), so the moved subtree's `previousWorld` is set back to last frame's drawn pose; the log measures it**; aiming and the flicker fix verified by the curator; **1.8.4: strafing in 1P put the musket ~16 units beside the dot: the 1P arms are drawn from their own camera at `FirstPersonState::firstPersonCameraObj` (IDs 50786 / 107123), not Improved Camera's world camera (its head anchor, ~16 units away while strafing), so 1P now aims along that camera's ray, corrected right before drawing (1.8.3's Main::Draw `Renderer::Begin` hook, ID 36555 +0x47; 1.8.3's IC `ResolveWeaponPositions` theory was wrong); unverified**). **SmoothCam's `use3DBowAimCrosshair` must stay false** (it moves the 3P dot off the centre HWYA shoots at): all three winning SmoothCam presets turn it on, so Settings ships `SmoothCamPreset1/2/3.json` copies with it off ([`ThirdPersonSpellAim`](ThirdPersonSpellAim.md)). Barrel lines per mesh = generated `ZenMusketHandling_Barrels.txt` (`tools/01`: musket = ADS eye line, pistol = bore; **rerun after FlintlockOverhaul `tools/06` or a gun mesh change**). 1.7.0/1.7.1 moved the HUD dot instead (misread request, removed): **`HUDMenu::AdvanceMovie` runs on worker threads (torn node reads), GFx positions read back in twips**; unverified in game

- **Source:** `src/MusketHandling/`
- **Ships:** *(no plugin — `SKSE/Plugins/ZenMusketHandling.dll` + `ZenMusketHandling.ini` + generated `ZenMusketHandling_Barrels.txt` (1.8.0))*
- **FormID block:** _(none)_

## Goal

Curator's direction (2026-10-19): **bows agile, muskets powerful but slower to use.** Two changes,
both for muskets only. A "musket" is a right-hand weapon that is a crossbow (`AnimationType: Crossbow`)
and whose record comes from a plugin in `[Muskets] Plugins` (default `OrdoLegionisMuskets.esp`, whose
14 WEAPs are all guns; both Ordo mods ship that filename). Bows, Enderal SE - Crossbows' crossbows and
the flintlock pistols (staves) are not affected.

## 1. No dodge straight after a shot

**Report:** dodging right after a musket shot skipped the reload.

**Why TK Dodge allowed it.** The active dodge DLL in Alpha 0.6 is **TK Dodge NG** (it outranks TK Dodge
RE's same-named `TK_Dodge_RE.dll`; its ini sets `EnableDodgeAttackCancel = false`). Its `canDodge`
(`itahol/TK-Dodge-NG`, `src/TKRE.cpp`) refuses only while `GetAttackState() != kNone` [upstream]. A
musket shot runs kBowReleasing → kBowReleased → kBowAttached (~1.6 s) → kBowNextAttack → kNone
(measured for [`CrossbowDrawFix`](CrossbowDrawFix.md)), but DAR Rifles' musket fire clip
`432102/dlc01/crossbow_release.hkx` is **2.4 s** long — `arrowRelease@0.133`, `arrowAttach@0.667`,
reload sound `@1.6` [verified, read with PyNifly]. So the engine is back at kNone while the reload is
still on screen, TK accepts the dodge, and the dodge clip replaces the rest of the reload.
Dynamic Dodge Shot is not involved: its `BowDodge 000802` needs `GetEquippedItemType == 7` (bow);
crossbows are 12 [verified from records].

**Fix.** TK starts a dodge with `player->NotifyAnimationGraph("TKDodge<Forward|Back|Left|Right>")` and
charges stamina only on the resulting `TKDR_DodgeStart` event [upstream]. The plugin hooks the player's
`IAnimationGraphManagerHolder::NotifyAnimationGraph` (`VTABLE_PlayerCharacter[3]`, vfunc `0x01`) and
drops any event starting with a `[Dodge] BlockedEvents` prefix (`TKDodge`) for `LockAfterShotMs`
(2300) after the attack state enters kBowReleasing/kBowReleased with a drawn musket. The lock ends
early if the musket is sheathed or swapped. A dropped dodge plays nothing and costs no stamina.

**1.1.0 (2026-10-21): attack-cancel is on now.** Since the 1.7.104 update the list's TK ini (shipped by
`Zenderal - Settings`, also `Input Defaults`/`Personal Keybinds`/CCS) has `enableDodgeAttackCancel =
true` [verified, `TK_Dodge_RE.log` 2026-10-21: "found enableDodgeAttackCancel with value true"], so TK
accepts a dodge in **any** attack state and fire → dodge → fire skips the reload outright, not only the
last 0.8 s of it. The setting stays on (it is how melee dodge-cancels work); instead, after
`LockAfterShotMs` the lock now also holds while the musket is still in its post-shot cycle
(kBowReleasing … kBowFollowThrough, the reload being kBowAttached), capped at `MaxLockMs` (5000) so a
stuck state cannot disable the dodge.

## 2. Slower movement while aiming

Bows and crossbows both move on `NPC_BowDrawn_MT 03580C` while drawn (EGO DS sets all speeds 80), so a
record edit cannot single out muskets. While a musket is raised or held aimed (attack state kBowDraw or
kBowDrawn) the plugin takes `[Aim] SpeedMultPenalty` (35) off the player's SpeedMult through the
**temporary** modifier — the one magic effects use — and gives it back the frame aiming ends (the shot,
a cancel, a sheathe). SpeedMult only takes effect when the engine recomputes movement speed, which a
carry-weight change forces, so each change is followed by a ±0.1 CarryWeight nudge.

**Saves.** A modifier is written into the save. The penalty is lifted on SKSE's `kSaveGame` message
(re-applied next frame if still aiming), and the amount still applied when SKSE writes the co-save
(`ZMSH`/`SLOW`) is undone on load. Uninstalling mid-aim is the one way to keep it: aim nothing while
saving before removing the DLL.

## 3. Reload on demand (1.2.0, 2026-11-03)

**Curator:** "the reload mechanic we did for pistols, where they don't immediately reload until you press the fire
button again". [`FlintlockOverhaul`](FlintlockOverhaul.md)'s ramrod reload now plays the shot alone (its *Reload on
demand* section), and the engine fires a musket whose shot did not reload it: five shots in 6.8 s, no `reloadStart`
(traced 2026-11-03, SpellAimTrace 1.4.1). So:

- **A shot empties the musket.** The same detection as the dodge lock (attack state into kBowReleasing/kBowReleased
  with a drawn musket) records that weapon's FormID as empty.
- **The next press reloads it.** While that musket is drawn and empty, the engine's attack press
  (`crossbowAttackStart` through `NotifyAnimationGraph`, `[Reload] AttackEvents`) is dropped, so it never fires, and
  `reloadStart` is sent in its place. Both 1hm graphs take that from `1HM_Ready_State` and from `CrossBow_AttackState`
  (a press during the short shot clip) into `CrossBow_ReloadState`, Zodd's reload clip with the ball, rod and loading
  sounds. That state has no `reloadStart` transition of its own, so the engine's repeats while the button is held,
  and presses during the reload, are refused and restart nothing.
- **The reload clip's `reloadStop` loads it** (its clip trigger, 0.195 s before the end), heard through the
  player's own `BSAnimationGraphEvent` sink (`VTABLE_PlayerCharacter[2]`, vfunc 0x01, as SpellAimTrace). A reload cut
  short (dodge, stagger, sheathe) leaves the musket empty, and the next press starts it again.
- The empty musket is kept in the co-save (`ZMSH`/`EMPT`, its FormID). Another musket drawn is loaded (the engine's
  draw loads it); the emptied one stays empty until its reload. NPCs are untouched.
- Quick Reload / Rapid Shot now count after a shot: the reload state plays `CrossBow_ReloadFast` (1.3x), and the
  ramrod mod's *both reload perks* copies retime exactly that clip.
- `[Reload] OnDemand=0` turns it off (then use shot clips that reload, or every shot fires again unloaded).
- **NPCs reload inside their shot.** This plugin only hooks the player, so the short shot clips are the player's
  alone (`Ramrod <mesh>, player`, 2026-11-05); musket NPCs play Zodd's whole shot with the reload in it. Before that
  they had the short shot too and fired every ~1.5 s ([`FlintlockOverhaul`](FlintlockOverhaul.md), *NPCs keep the
  whole shot*). Verified in game 2026-11-05.

The dodge lock is unchanged: `LockAfterShotMs` still holds 2.3 s after a shot, now longer than the 1.24 s shot clip.

**1.3.0 (2026-11-03, curator: "users are also exploiting unequipping muskets and pistols to avoid the reload"):**
1.2.0 kept one FormID, the musket the last shot emptied. Re-equipping that one kept it empty, but firing a second
musket replaced the record, so two muskets swapped back and forth never needed a reload. Now:
- The musket in hand (drawn or not) and whether it is empty (`g_handForm`, `g_handEmpty`); every musket put away
  empty is kept by base form with a count (`g_stowedEmpty`). `SyncHand`, once a frame in the player's update, sees
  the hand change: a swap and back inside the inventory menu changes nothing.
- Taken up again, a musket is empty if **every** one of its form the player has out of the hand is. The engine
  doesn't say which of several alike it equipped, so a loaded one is assumed while the player has any (a second
  loaded musket of the same kind is a fair spare). Counts are capped by what the player still has: one sold or
  dropped counts as a loaded one gone.
- Co-save `ZMSH`/`EMPT` version 2: the hand's musket and flag, then (FormID, count) pairs. A 1.2.0 save's single
  FormID (version 1) loads as one musket put away empty, which the first frame takes up if it is in hand.
- Only the musket's own reload (`reloadStop` with it in hand) loads it; NPCs untouched.

Built 2026-11-03 (backup of 1.2.0's source and DLL in `E:/Zenderal-backups/2026-11-03-musket-handling-1.2.0/`).
**Verified in game 2026-11-03**: the curator's musket ↔ pistols swaps; its log took the musket up `EMPTY` after every
swap and the next press played the reload. The pistols got the same in the Flintlock script ([`FlintlockOverhaul`](FlintlockOverhaul.md),
*Put away empty*).

## 4. Enemies' pistol reload casts (1.4.0, 2026-11-11)

Not about muskets: [`PistolRamrodReload`](PistolRamrodReload.md)'s enemy script (*Enemies reload too*) starts an NPC's
pistol reload the way the player's script does (the hand's request variable `fZenPistolReloadL/R` at 1, `bWantCast<side>`
false → true, `M?h_SpellAimedStart`, `M?h_SpellRelease_Event`). [`ZenPistolNPCTrace`](ZenPistolNPCTrace.md) showed
why most were refused: an NPC's graph takes the `bWantCast` edge on its own update, 0.1–0.2 s after Papyrus sent the
events, so they reached it before `BeginCastLeft` and were refused, and the graph then left its casting state
(`CastStop`). The one reload that played had `M?h_SpellAimedStart` land in the same millisecond as `BeginCastLeft`.

So this hooks the `Character` graph event sink (`VTABLE_Character[2]` vfunc 0x01: every non-player actor) and answers
`BeginCastLeft` / `BeginCastRight` of an actor whose request variable is set, at once, with `M?h_SpellAimedStart`
(+ `MRh_SpellReady_Event` for the right hand) and `M?h_SpellRelease_Event`. The engine answers its own casts the same
way, on the same thread (trace: the AI's `MLh_SpellAimedStart` in the same millisecond, same thread, as its
`BeginCastLeft`). The AI's own casts leave the request at 0 and are untouched; the player is a `PlayerCharacter` and
never comes through here. `[Pistols] NpcReloadCast` (1) turns it off; with `Log=1` each answer is logged with whether
the graph took the events. 1.3.0's DLL and ini are in `E:/Zenderal-backups/2026-11-11-musket-handling-1.3.0/`.
Built and deployed to Patch Collection 2026-11-11. Ninth test: every enemy reload asked for started, the events taken.
**1.4.1 (same day):** the request is cleared as it is answered, one answer per reload. With the request still set, a
second `BeginCast` (the graph raises one when a cast is thrown away and `bWantCast` is still on) was answered too, and
that cast, at a charge that pays for a bullet, fired a real shot mid-reload (eleventh test). Unverified in game.
**1.5.0 (2026-11-12):** while a reload it answered is still on that hand's cast (at most 5 s), the enemy's attack, bash
and block events are refused (a `Character` `NotifyAnimationGraph` hook, `VTABLE_Character[3]` vfunc 0x01;
`[Pistols] NpcReloadBlockedEvents`, prefixes). Curator: "why are enemies no longer pistol reloading?" against a
pistol-and-dagger bandit: ZenPistolNPCTrace showed its reload playing (ball, rod, both sounds) and its AI's
`attackStart` 1.6 s in, a dagger swing that ended it, in nearly every reload; only the script's 4 s fallback ever
loaded its gun. 1.4.1's DLL and ini: `E:/Zenderal-backups/2026-11-12-musket-handling-1.4.1/`. Unverified in game.

## Tuning

All in `ZenMusketHandling.ini`: `LockAfterShotMs`, `MaxLockMs`, `BlockedEvents`, `SpeedMultPenalty` (0 = off),
`Plugins`, `Log`. Since 2026-11-13 `Plugins` also lists `Zenderal - Clockwork Thunder.esp`
([`ClockworkThunder`](ClockworkThunder.md), a musket defined in its own plugin); any new musket WEAP of ours needs
its plugin added there (repo `data/` copy and Patch Collection's live one). With `Log=1`, `My Games\Skyrim Special Edition\SKSE\ZenMusketHandling.log` records
each musket shot and each dropped dodge with its delay after the shot — use it to tune the lock.

## Status

1.0.0 built 2026-10-19; **it never ran** — the mod sat unticked in Ultra (`-Zenderal - Musket Handling`)
and absent from Alpha 0.6, and no `ZenMusketHandling.log` existed on 2026-10-21. 1.1.0 built (SE + AE
address IDs; the list runs 1.7.104) and copied to the MO2 mod 2026-10-21; tick it in the profile.
**Unverified in game:** that the lock covers the whole visible reload (both first and third person),
and that the SpeedMult change is felt at once while aiming.

**The live copy is Patch Collection's** (`Zenderal - Patch Collection/SKSE/Plugins/`; the standalone MO2 mod is gone
from the list). 1.1.0 ran there on 2026-11-03 (its log caught all five test shots). **1.2.0** (reload on demand) built
and copied over it 2026-11-03; 1.1.0's DLL and ini are in `E:/Zenderal-backups/2026-11-03-musket-handling-1.1.0/`.
**Reload on demand verified in game 2026-11-03** (curator: "Musket reload works great"; its log: 6 shots, 5 presses
turned into reloads, each loaded on `reloadStop` 2.46 s later; no shot fired empty).

## If it misbehaves

- Dodge still cuts the reload: check the log. No "Musket shot" line → the weapon is not matched (check
  `Plugins`). Shot logged but no "Dropped" line → the dodge came after `LockAfterShotMs`; raise it.
- Speed stays low after aiming: check `player.getav speedmult` (100 expected with no other effects).

## 1.6.0 (2026-11-20): no aim penalty with Run and Gun

AmiableGlobe: Prophecy's Run and Gun promises full speed while aiming a musket, but this plugin's `[Aim] SpeedMultPenalty` (35) still applied on top of the graph flag the talent sets. New ini key `[Aim] NoPenaltyPerk = <plugin>|<hex id>` (shipped as `Zenderal - Prophecy.esp|000818`): with that perk on the player the penalty is 0. The perk is looked up once, on the first aim check after data load (`NoPenaltyPerk ... -> found` in the log). Unverified in game.

## 5. The gun points at the crosshair (1.8.0–1.8.4, 2026-12-06)

**Reports (curator, 2026-12-06):** in third person the aimed pistol pointed below and right of the dot; in first
person the Clockwork Thunder's ring scope swung round the dot while walking (about ±140 px at 1440p in the
recording; centred standing still). The curator's words: "I want the gun to point up towards the crosshair not the
crosshair to move to the barrel. in first person ... I want it static and the gun to behave the same when primed to
fire". The dot stays at the screen's centre; the gun is moved onto it.

**Where the first-person bob comes from.** In the first-person skeleton `Camera1st [Cam1]` hangs straight off
`NPC Root`, while the arms hang off `NPC Spine2` (`Root → LookNode → Translate → Rotate → COM → Spine → Spine1 →
Spine2 → clavicles`). SpellAimTrace measured the render camera exactly at `Camera1st` (the first-person pass's own
camera; Improved Camera's world camera can stand elsewhere, see 1.8.4 below). So any motion of
`LookNode`…`Spine2` in the clips that play (the walk/run layer; Zenderal - Musket Aim Fix ships only the aim, idle,
release and reload clips, not the movement) moves the gun against the camera. The fix does not depend on which clip it
is.

**Barrel lines** (`tools/01-build-barrel-lines.py` → `data/SKSE/Plugins/ZenMusketHandling_Barrels.txt`, generated,
committed): one line per gun mesh, `model|kind|origin|direction`, in the frame of the node the mesh hangs from
(`Weapon`/`Shield`), with the mesh root's own transform applied.
- **Muskets:** the ADS eye line, i.e. the camera's forward ray at frame 0 of the deployed `ADS <mesh>`
  `crossbow_idledrawn` ([`FlintlockOverhaul`](FlintlockOverhaul.md) `tools/06`, Zenderal - Musket Aim Fix). Its origin
  is moved along the line to level with the front sight. The script asserts that the front sight measures
  `-SIGHT_DROP_DEG` within 0.3° and the roll is under 0.3°. Clockwork Thunder's mesh gets the Nehrimese rifle's line
  after a barrel-slab check (top and lateral centre of the front 30% agree within 0.3 units). Its ring scope lifts
  the rear sight, so the sight-line check cannot be used on it.
- **Pistols:** the bore from the muzzle centre (`PistolRamrodReload` `pistol_bore`). The models come from the
  Flintlock pistols' FirstPersonModel statics, which are also the 3P model ([`LoopPistolAnims`](LoopPistolAnims.md)),
  plus Reversal Shadow.
- **Rerun** after any musket ADS rebuild (FlintlockOverhaul `tools/06`), a new gun mesh, or a pistol mesh change.
  Then copy the txt into Patch Collection.

**Runtime.** Third person runs in `PlayerCharacter::Update` (vtable 0 vfunc 0xAD, main thread, after the original).
First person runs right before the frame is drawn (1.8.3: the `Renderer::Begin` call in `Main::Draw`, ID 36555 +0x47),
after every update of the frame, and lines the gun up with **the camera the first-person pass draws from** (1.8.4: the
first-person camera node, not Improved Camera's world camera; see the strafing postmortem below):
- The gun is a biped object of the current view (`GetBiped(firstPerson)`) whose part model, WNAM static model or
  WEAP model is in the file. The left hand is slot `kShield` or a parent node named `Shield*`. Its hand node must be
  sane (finite, unit rotation, scale 0.5–2, within 1000 units of the camera).
- **Aimed** means one of:
  - A pistol hand whose `MagicCaster` state is not `kNone` and whose `fZenPistolReloadL/R` is below 0.5.
  - A musket in attack state kBowDraw/Drawn/Releasing/Released.
  - In **first person only**, a drawn musket at kNone too: the Musket Aim Fix holds it at the eye whenever it is
    drawn.
  - Excluded: our own on-demand reload (`reloadStart` taken, until `reloadStop` or 6 s) and the engine's
    kBowAttached/NextAttack/FollowThrough states.
- **Sights** (first person, a musket): the eye line is laid on the first-person camera's ray: from
  `FirstPersonState::firstPersonCameraObj`'s world position along the world camera's forward (1.8.4). `NPC Spine2` of
  the 1P skeleton is turned about the eye line's point onto that forward, then slid so that point is on the ray. That is exactly
  the ADS clip's frame-0 sight picture (front sight 1° under the dot), wherever the walk put the arms. The shot's kick
  moves `Camera1st` with the arms, so it still shows.
- **Point** (pistols in both views, muskets in third person): the camera's ray is traced along `kProjectile` for
  `MaxDistance` (8000), passing through the player. The distance is kept at least `MinAimDistance` (400) past the
  turning bone and smoothed over 0.1 s, so an edge passing under the dot does not snap the gun. The gun is turned
  about its pivot so the barrel points at that point: the aiming hand's `NPC R/L UpperArm` for a pistol, `NPC Spine2`
  for a musket. Eight iterations, since turning moves the muzzle; a turn that still misses by more than 1° is not
  applied (logged as "turn does not reach the crosshair"). In first person (a pistol) the point is taken as far along
  the first-person camera's ray (1.8.4), so the bore points at the dot as the 1P pass draws it; what the dot is on is
  still traced from the world camera.
- **Held by state (1.8.1).** The correction comes on over `BlendTime` (0.15 s) when the gun is aimed and goes off over
  the same time when it is no longer aimed or the player sprints. How far off the raw pose is does not fade it; only a
  gun really lowered lets go: past `SightsMaxAngle` 45° / `SightsMaxOffset` 60 units (sights) or `PointMaxAngle` 45°
  (point). Reload and sheathe are not "aimed", so they stay their clips.
- **How the bone is moved:** the target world transform is converted into the bone's local transform under its
  (unchanged) parent, and the bone's subtree is updated (`NiAVObject::Update`), so arms, hands and the gun follow.
  The game's next animation update writes the local again. A local the game did not write again (no animation update
  in between) is put back before the next correction, so nothing piles up. The log counts both cases.
- Shots: Hit Where You Aim aims them at the crosshair's point, as before 1.7.0. No hook of ours.
- **Log** (`Log=1`):
  - `Gun aim on: … turning '<bone>'` / `Gun aim off: …` when a hand's correction starts or ends.
  - Every `TraceSeconds` per hand: frames corrected, weight, barrel error now and at most (degrees, units), what is
    left after the move (should be ~0), and how often the game wrote our pose again vs left it alone.
  - 1.8.4, first person: `1P: corrected before drawing in N frames; first-person camera vs Improved Camera's world
    camera up to G units; left when the first-person pass reads its camera at most Y (R reads; that camera moved since
    the correction up to D units); camera root vs rendering camera up to Z deg`. G is how far IC's camera stands from the
    one that draws the gun (~16 while strafing, ~1 standing). Y is measured from the position the 1P pass really uses
    (a hook on ID 36561 +0x368, its call to ID 50786) and should be ~0; D should be 0; Z checks the camera root's
    axes against the world `NiCamera`, whose rotation the 1P camera copies.
  - At load: `Renderer::Begin … hooked at ID 36555 +0x47 (it called ID 77245 as the game does)` and `First-person
    camera read … hooked at ID 36561 +0x368 (it called ID 50786 …)`, or which other plugin's hook they chained onto.

`[GunAim]` keys: `Enabled`, `Sights`, `SightsMaxAngle`, `SightsMaxOffset`, `Point`, `PointMaxAngle`,
`MinAimDistance`, `BlendTime`, `MaxDistance`, `TraceSeconds`. 1.6.0's DLL and ini:
`E:/Zenderal-backups/2026-12-06-musket-handling-1.6.0/`. 1.8.4 deployed into Patch Collection 2026-12-06. Aiming
(1.8.1) and the flicker fix (1.8.2) verified by the curator; 1.8.3 changed nothing for strafing (curator); **1.8.4
(strafing) unverified in game.** To check:
- 1P musket, strafing left and right: the scope stays on the dot (the 1.8.4 trace's Y ~0 while G reads ~16).
- 1P musket, walking and running: the scope ring stays round the dot; the gun still kicks on a shot; reload, sprint
  and sheathe look as before.
- 3P pistol and 3P musket aim: the barrel points at the dot, near and far.
- 1P pistol aim: the bore on the dot.
- The log's `gun aim` lines: "left after the move" ~0; "the game wrote again" counting up every frame. If the gun
  still bobs while the log shows the correction, something moves the arms or the camera later in the frame than this
  hook.
- No change on bows, staves or spells (no barrel line, never touched).

**1.8.0's test (2026-12-06, curator + recording `2026.12.06 - 15.37.16`): "the musket flickers" in both views, and in
third person "the rounds aren't landing on the crosshair".** Three causes, the first two fixed in 1.8.1:
- **Flicker = the error fade.** 1.8.0 scaled the correction down as the raw pose's error grew (full to 8°/4 units, none
  from 20°/15). Walking carried the raw 1P pose up to 14 units off and a quick look up past 20°, so the correction
  dropped out for a frame or two and came back: the gun jumped ~118 px (recording, 3360×1440) and frame generation
  drew the jump as a ghosted flicker. Held by state since (above).
- **Third person flapped and fell short.** The same fade flapped on and off at its edge. The aim point could be as near
  as 100 units past the muzzle, where turning the spine or shoulder cannot bring the barrel onto it in three
  iterations (residuals up to 22° in the log). Now `MinAimDistance` 400 past the pivot, eight iterations, and a turn
  that misses is not applied.
- **The 3P crosshair itself moved: SmoothCam's `use3DBowAimCrosshair` was on again.** It puts the bow/crossbow
  crosshair where a parallel shot from the weapon would land, while Hit Where You Aim sends the shot to the screen
  centre: the dot and the hits disagreed. It was set off on 2026-10-29 ([`ThirdPersonSpellAim`](ThirdPersonSpellAim.md))
  but `Zenderal - Settings`' `SmoothCam.json` read `true` (last written 14:30 that day), and **all three winning
  SmoothCam presets turn it on** (1 Apostate, 2 Veldun fomod files, 3 Hellblade), so a preset load undoes it. Settings
  now ships copies of `SmoothCamPreset1/2/3.json` with both 3D crosshairs off (`use3DMagicCrosshair` off too), next to
  its `SmoothCam.json`. Backup: `E:/Zenderal-backups/2026-12-06-smoothcam-3d-crosshair/`.

**1.8.1's test (2026-12-06, recording `2026.12.06 - 15.53.08`): "aiming is good now, however the muskets still flicker
/ look fuzzy when aiming".** Measured in the recording (Laplacian sharpness of a fixed box on the Clockwork Thunder, 1P
sights): the gun alternates crisp / smeared on every other frame, ~1300 vs ~500, while the arm (1.15×) and the
background (1.3×) barely change, and **it does so with the camera perfectly still** (177 still frames: same pattern).
Its position holds within ~1 px. The 14:32 recording, before any correction, shows no such split (the gun ~1.1–1.7×,
like the scene). So frame generation interpolates the gun as if it moved: its motion vectors are wrong.

**Cause, from the disassembly (1.7.104):** `NiAVObject::UpdateWorldData` (vtable slot 0x30, ID 70539) copies `world`
into `previousWorld` (+0xB0, what the renderer draws motion from) only on a node's **first** update in a frame: it
compares `lastUpdatedFrameCounter` (+0x104) with a global counter that `Renderer::End` (ID 77246) increments, unless the
`NiUpdateData` flags carry 0x2. If the game's skeleton update reached the bones without that copy, this plugin's
`Update` is the frame's first and records this frame's **uncorrected** pose as "last frame". The gun then seems to jump
by the whole correction every frame. Which writer the engine's skeleton update uses was not settled statically (58
full copies of +0xB0 in the exe), so **1.8.2** measures it and fixes it in the same build:
- `UpdateKeepPrevious` snapshots `previousWorld` for every node of the moved subtree before the `Update`. Where the
  `Update` changed it, i.e. did the frame's copy, it is set to the world this plugin left on that node at the end of
  its hook the frame before, which is what was drawn. Where the engine had already copied, nothing is touched, so the
  fix cannot make motion vectors worse in that case. It only uses last frame's value when the previous frame ran too.
- The trace line adds "previous positions our update overwrote N (set back to last frame's M, error up to X units)".
  N > 0 with X at the size of the correction confirms the cause; N = 0 means the cause is elsewhere (next suspects: the
  renderer's own per-geometry previous transform, or frame generation's optical flow on the gold's moving reflections
  and the tube's lightning).

**1.8.2's test (2026-12-06, recording `2026.12.06 - 16.05.19`): "the muskets no longer flicker but ... when strafing
left or right in first person the musket no longer aims towards the crosshair".** In the recording the musket stays
parallel to the view but sits beside it while strafing, so in perspective it looks angled towards the screen centre (the
small ring that seems to move is the rifle's front aperture sight, not the HUD dot). The 1.8.2 log agrees: the raw eye
line was ~1 unit off the ray standing, **14.9–16.3 units** in the strafe windows, all corrected in our hook ("left after
the move" 0.02), so the error came in later in the frame.

**1.8.3's theory, which was wrong: Improved Camera's `CAMERA::Manager::ResolveWeaponPositions`** (IC 2.0.0.2326, RVA 0x34330, read from its
.pdb-named disassembly). It runs inside IC's `PlayerCamera::Update` hook, i.e. after `PlayerCharacter::Update`. When
first-person arms are on, a hands state is set and the camera type at `manager+0x1B8` is 0, it takes delta = IC's camera
position (`manager+0x1DC`) minus the vanilla camera position (`manager+0x5C`). For each of the 1P `WEAPON`,
`NPC L MagicNode [LMag]`, `NPC R MagicNode [RMag]` and `NPC Head MagicNode [Hmag]` nodes, a lambda (0x34580) adds that delta,
rotated into the parent's frame, to the node's **local translate** and calls `UpdateWorldData` (vfunc 0x30). IC's camera
is the 3P head anchor; strafing swings it ~16 units sideways from the vanilla `Camera1st`. 1.8.2 had already slid
`Spine2` (arms and gun) onto the ray measured at the player update, so IC then shifted the gun by the same amount again:
double compensation. The animation writes `WEAPON`'s local every frame, so IC's add does not pile up.

**1.8.3 fix:** first person is corrected at the end of the frame's updates instead: a `write_call<5>` on Main::Draw's
call to `BSGraphics::Renderer::Begin` (ID 36555 +0x47, ID 77245), main thread, once per player update (a flag set in
the player update; pauses and loading screens draw without one). There the gun's line already carries IC's shift and the
camera is final, so `Spine2` is moved by what is really left. Only `Renderer::End` (ID 77246 +0xBB) advances the frame
counter `UpdateWorldData` compares against, so this is still the game's frame. The engine's update has already copied
`previousWorld` (motion vectors stay right; the trace's "previous positions our update overwrote" should read 0 in
first person). Third person stays in the player update. Each pass puts back only its own poses (`g_applied[pass]`). If the
Begin site is not a 5-byte call at load, first person stays in the player update and the log says so. The Begin hook is
kept in 1.8.4 (it is the frame's last point before drawing).

**1.8.3's test (2026-12-06): "that didn't change anything".** Its log: right before drawing, the raw eye line was still
**16.0 units** off the world camera's ray in every strafe window ("barrel off 0.9 deg / 16.0 units now"), and the move
left 0.02. So IC's shift never reached the gun (its conditions do not hold in this setup), and the gun had been put
exactly on the world camera's ray and still showed 16 units beside the dot. The "left on the drawn frame 21.4" read at
`Renderer::End` was measured against the world camera after the draw had moved things: meaningless.

**Real cause: the first-person pass draws from its own camera** (1.7.104 disassembly):
- ID 36561 +0x368 calls ID 50786 with the `PlayerCamera` and an out point. 50786 returns
  `PlayerCamera+0xB8` (`cameraStates[kFirstPerson]`, the `FirstPersonState`) `+0x58` (`firstPersonCameraObj`, the 1P
  skeleton's `Camera1st`) world translate (`+0xA0`), or globals 410468–410470 if there is none. The result lands at
  IDs 415027–415029.
- ID 107123 (called from 36559 +0x27C) sets the 1P `NiCamera` (ID 415007): position = that point (plus the
  precision shift it also applies to the 1P scene root, so it cancels), rotation copied from the world scene camera.
  Improved Camera hooks 107123 +0x106 (`NiCamera_Projection_FirstPerson`), but only to change the 1P FOV.
- Improved Camera places only the world camera (the scene and the HUD dot). Its camera is the 3P head anchor, which
  the strafe clips swing ~16 units sideways, while `Camera1st` hangs off the 1P skeleton's `NPC Root`. The ADS clip
  lines the sights up with `Camera1st`, so without this plugin the gun sits on the dot while strafing. 1.8.0–1.8.3
  slid it onto the world camera's ray: 16 units away from the camera that draws it. Standing still the two cameras
  are ~1 unit apart, which is why aiming looked right.

**1.8.4 fix:** first person aims along the first-person camera's ray: position = `firstPersonCameraObj`'s world
translate, forward = the world camera's (the 1P camera copies its rotation). Sights lay the eye line on that ray; a 1P
pistol's aim point is taken as far along it. What the dot is on is still traced from the world camera, and third
person is unchanged. The trace hooks the 50786 call (ID 36561 +0x368) and measures what is left on the gun from the
position the 1P pass really reads, plus how far IC's camera stands from it.

**History: 1.7.0/1.7.1 moved the dot instead (removed in 1.8.0).** The first reading of the request ("Crosshair follows
barrel", picked from a question) moved Vel'dun's `_root.HUDMovieBaseInstance.Crosshair` to where the barrel pointed,
from `HUDMenu::AdvanceMovie`, and aimed the gun's shot there through HWYA's launch-angle call (ID 44200 +0x201). Lessons
kept:
- `HUDMenu::AdvanceMovie` runs on **worker threads** (six thread IDs, never the main thread). Node transforms read
  there were torn: the 1P `WEAPON` node came back at the world's origin (~80,000 units from the camera) on many
  frames, and shots aimed from such a sample went 45–80° wide. Read skeleton transforms on the main thread.
- A GFx display object keeps `_x`/`_y` in **twips** (1/20 unit): a position read back is up to 0.025 off what was
  written. A 0.01 "did someone else move it" check took every frame's moved position as the clip's own place and the
  dot ran off the screen for good.
