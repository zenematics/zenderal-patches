# EventualityWeaponFix → recompiled `_00E_FS_NQ01_Functions`

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** recompiled `_00E_FS_NQ01_Functions`
- **Block:** none

A Drop in an Ocean, second eventuality: the player copy the archer kills got a copy of the player's equipped weapons and dropped them; only the copy was deleted, so the player could pick up a duplicate (reports 2026-11-28). Dropped (FF) refs of those forms are blocked from activation after the kill and deleted with the copy (PO3). Forked from SureAI's source; live copy in Patch Collection. Unverified in game

- **Status:** built 2026-11-28. **Unverified in game.**
- **Shape:** script only, no plugin. A fork of SureAI's `_00E_FS_NQ01_Functions` (ScriptsEnderal.zip 2.1.4.4).
  Properties are the same 141 as base Enderal's; the fix adds non-property variables only.
- **Ships in:** `Zenderal - Patch Collection` (`Scripts/` + `Scripts/Source/`, deployed 2026-11-28). No other mod in
  the list ships this script.
- **Needs:** powerofthree's Papyrus Extender (`FindAllReferencesOfFormType`).
- **Generated:** `tools/01-build-eventuality-weapon-fix.py` (added code in `tools/fix_body.psc.txt`). It checks that
  SureAI's source rebuilds to the shipped `.pex`, then that the fork keeps every shipped string and property.

## The report

GreaseLord and cptflame (Discord, 2026-11-28, "Drop in the ocean bug"): when you take the orb and see the
eventuality where the player dies, the player drops a copy of the weapon they have equipped (first seen with
Whisper), so you end up with two. cptflame: any equipped weapon is duplicated.

## Cause

Forgotten Stories' *A Drop in an Ocean* (`FS_NQ01 0438AB`), scene `FS_NQ01_SC04_Cloister_03`:

- `StartSC04` places a copy of the player's base (`PlaceActorAtMe(Player)`) at
  `FS_NQ01_SC04_PlayerCopySpawnMarkerREF` and gives it a copy of each worn armour slot and of **both equipped
  weapons** (`AddItem` + `EquipItem`).
- `SpawnArcherAndKillPlayer` (scene fragment) has the archer shoot it, then `KillEssential`.
- A dying actor drops the weapons in its hands to the ground as new (`FF`) references. `BlockActivation` was set
  on the copy only, not on what it drops.
- `StopSC04` (scene end) deletes the copy and the archer, not the dropped weapons.

So every playthrough leaves the player's equipped weapon(s) on the cloister floor for the taking. Base Enderal
behaves the same; nothing in the list causes it.

The main quest's other player copy (`_00E_MQ08_QuestFunctions.CreatePlayerCopy`, *Into the Deep*) empties the copy's
inventory before killing it, so it does not have this bug.

## Fix

Three calls in SureAI's functions:

| Where | Call | Does |
|---|---|---|
| `StartSC04`, after the weapons are read | `ZP_Remember(Left, Right, Shield)` | remembers the forms given to the copy |
| `SpawnArcherAndKillPlayer`, after the kill | `ZP_LockDropped()` | for 3 s, every 0.2 s: each created (`FF`) WEAP/ARMO reference of those forms within 600 units of the copy gets `BlockActivation(True)` and is listed |
| `StopSC04`, before the copy is deleted | `ZP_DeleteDropped()` | scans once more, then disables and deletes the listed references |

A save made mid-vision before this fork has nothing remembered; the scan then uses what the player has equipped.
Log: `[ZP Eventuality weapons]`.

Players who already took a duplicate keep it (it is an ordinary item now).
