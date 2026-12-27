# ElixirRatTailFix

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Elixir Rat Tail Fix.esp` (in Patch Collection)
- **Block:** none

The Elixir (`FS_NQ05 01C82F`) counts `SkeeverTail 03AD6F`, which Enderal Food & Harvest renames Rat Tail while naming other items Raw: Rat Meat; the quest asked for rat meat (3 reports). **Owns** the quest and Mirell's recipe `01C84E`: FS's records with their three English strings saying rat tail; not localized. Ticked in Ultra + co-op. Generated. Unverified in game

- **Source:** `src/ElixirRatTailFix/` (generated: `tools/01-build-elixir-rat-tail-fix.py`)
- **Ships:** `Zenderal - Elixir Rat Tail Fix.esp` (ESL, HEDR 1.7, not localized), copy in Patch Collection; ticked in
  Ultra + co-op after the EVGAT Shipwreck Fix (2026-12-06; position free: nothing else overrides its records).
- **FormID block:** none (two overrides)
- **Status:** built 2026-12-06; unverified in game.

## Why

Player reports (Scassy the Bulbasaur 2026-10-21, PuzzledPanda, Zesty Resty 2026-11-28): Forgotten Stories' quest
**The Elixir** (`FS_NQ05 01C82F`) asks for rat meat, and the Raw: Rat Meat in the inventory is not counted.

The quest counts `SkeeverTail 03AD6F` (script property `SkeeverTail`, global `_00E_FS_NQ05_SkeeverTailCountGlobal`),
which Enderal and EGO name *Rat Meat*. **Enderal Food & Harvest.esp** renames it *Rat Tail* and gives *Raw: Rat Meat*
to other items (`CharredSkeeverHide 052695`, its own ALCH `0014E6`), so the quest's words point at the wrong item.

## Fix

FS's quest and Mirell's recipe (`_00E_FS_NQ05_Rezept 01C84E`) verbatim with their three English strings changed:
objective "Gather a rat tail for the elixir", recipe "one rat tail" / "Hack the rat tail into small pieces". A binary
scan of Ultra found no other overrider of either record. The plugin is not localized, so other languages fall back to
English (the list is English). Round trip: quest identical, recipe identical but for block indentation.

Retire if Food & Harvest changes its naming.
