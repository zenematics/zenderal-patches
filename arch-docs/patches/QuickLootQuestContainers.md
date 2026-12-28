# QuickLootQuestContainers → `QuickLootIE.json` in `Zenderal - Settings`

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `QuickLootIE.json` in Zenderal - Settings (generated)
- **Block:** none

QuickLoot IE loots a container without its `OnActivate`, so quest containers that `BlockActivation()` and advance on activation never fire: Cuthbert's Legacy stalled at FS_NQ07 310 (mound `024A7D`, 3 player reports 2026-11-24/25). Its `containerBlacklist` + the mound and the main quest's MQ06 chest ref `03BE55` (27 → 28, 30 → 31); the only 2 such containers in Enderal's scripts (scan 2026-11-28). Settings outranks QuickLoot IE; rerun `tools/01` after a QuickLoot IE update. Unverified in game

- **Status:** built 2026-11-28. **Unverified in game.**
- **Shape:** config only, no plugin. `tools/01-build-blacklist.py` writes `SKSE/Plugins/QuickLootIE.json` into the
  `Zenderal - Settings` MO2 mod, which outranks `QuickLoot IE` (modlist line 78 vs 180). It ships with Settings.
- **Rerun** after a QuickLoot IE update (it copies QuickLoot IE's own JSON text, comments kept, and appends entries).

## The report

GreaseLord + two players (2026-11-24/25): in Forgotten Stories' *Cuthbert's Legacy* (`FS_NQ07 01CA09`) you follow
the ghost into the cave and dig up Maxus' belongings, but can then never talk to him; the quest stalls.
`setstage FS_NQ07 320` moved it on.

## Cause

The dirt mound is container `_00E_FS_NQ07_TreasureMound 024A7D` with `_00E_FS_NQ07_ErdhaufenScript`: `BlockActivation()`
at init, and `OnActivate` opens the container (`Activate(player, true)`), waits 0.2 s and sets stage **310 → 320**.
Stages 310 and 320 run no quest fragment; 310 comes from a dialogue line (`TIF__01024A74`), 320 only from the mound.

**QuickLoot IE** shows a container's loot when the player looks at it and takes items itself, so the container's own
`OnActivate` never runs and the quest stays at 310. Its config ships a `containerBlacklist` for exactly this class
(its comment: Gunjar *"must be interacted with directly to progress the intro quest"*); a blacklisted container gets the
vanilla container menu, which runs the script.

**Other containers of the same kind** (scan 2026-11-28 of Enderal's 2.1.4.4 script source): 17 scripts call
`BlockActivation()` and set a stage or objective in `OnActivate`. Two sit on containers:

| Container | Script | Why it matters |
|---|---|---|
| `_00E_FS_NQ07_TreasureMound 024A7D` (base, FS) | `_00E_FS_NQ07_ErdhaufenScript` | FS_NQ07 310 → 320 |
| MQ06 chest ref `03BE55` (base `_00E_MQ05Container 03BE54`) | `_00E_MQ06_ChestScript` | **Main quest**: MQ06 27 → 28 and 30 → 31 |

The NQ09 casket (`0C91E0`, `_00E_NQ09_CasketScript`) advances on `OnHit`, not activation: left alone.

## Fix

Both added to `containerBlacklist` (`Enderal - Forgotten Stories.esm|024A7D`, `Skyrim.esm|03BE55`). The generator
asserts the list is found, the entries were not already there, and each lands exactly once in the parsed result.

Players already stuck: `setstage FS_NQ07 320` (Cuthbert's Legacy). For MQ06, the matching stage (28 or 31).
