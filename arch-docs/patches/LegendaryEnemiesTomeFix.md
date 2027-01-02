# LegendaryEnemiesTomeFix → `Zenderal - Legendary Enemies Tome Fix.esp`

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - Legendary Enemies Tome Fix.esp`
- **Block:** none

Legendary enemies dropped base Enderal tomes EGO retired (Panic Rank II `137454` from an Old Tunnel minotaur; player report 2026-11-17): Enderal Legendary Enemies Enhanced's reward lists `LEE_RewardSpellTome_L01`–`L40` (`000F52`–`000F56`) verbatim minus their 52 retired tomes ("no longer used" on the winning book or spell). Since 2026-12-28 also minus the Master tomes that belong to one merchant or enemy (26 entries in L20, L30, L40; read from Magic Patches' `tools/exclusive-tomes.json`). **Sole owner of the five lists.** Load directly after `EnderalLegendaryEnemiesEnhanced.esp`; rerun after Magic Patches `tools/24`. The first version is in Patch Collection, ticked in Ultra + co-op directly after LEE (2026-11-20). Generated. Unverified in game

- **Status:** built 2026-11-19, Spriggit round trip identical. **Unverified in game.**
- **Shape:** patch, ESL, HEDR 1.7, no new records. Five LVLI overrides.
- **Masters:** Skyrim.esm, Update.esm, Enderal - Forgotten Stories.esm, `EnderalLegendaryEnemiesEnhanced.esp`.
- **Load after** `EnderalLegendaryEnemiesEnhanced.esp` (Ultra position ~501). Magic Patches loads far earlier
  (~393), so it cannot own these lists: a plugin can't master one that loads after it.
- **Ships in:** `Zenderal - Patch Collection` (deployed there 2026-11-19). Ticked in Ultra and Ultra - Co-op
  (testing) directly after `EnderalLegendaryEnemiesEnhanced.esp` (2026-11-20).
- **Generated:** `tools/01-build-tome-fix.py`. Rerun after an LEE or EGO update (re-serialize LEE into
  `reference/mods/LegendaryEnemiesEnhanced/` first).

## The report

Puffer (2026-11-17): a minotaur in the Old Tunnel (`AlterStollen 04D5B1`) dropped "Spell Tome: Panic (Rank II)",
value 40, whose text reads *"This spell is no longer used in the Gameplay Overhaul…"*.

## Cause

Value 40 is base Enderal's `_09E_SpellBookPanic 137454`; EGO's Rank II tome is `137455` (value 65). EGO renumbered
several spell lines and retired the old ranks (spell text replaced, e.g. `_05E_Feuerballunused 085609`), and took
their tomes out of every loot and trader list. A byte scan of every plugin in `mods/` for `137454` found only the two
Apocalypse copies (whose `_00E_SpellBooksLootA` loses to Magic Patches, which carries EGO's list) and **Enderal
Legendary Enemies Enhanced**: legendary enemies drop a reward from its own lists `LEE_RewardSpellTome_L01/L10/L20/L30/L40`
(`000F52`–`000F56`), which were built from base Enderal's tomes. Those five lists hold 52 retired-tome entries
(8 / 10 / 8 / 8 / 18): Fire Ball, Frostwind, Chain Lightning, Flamebite, Ice Breath, Grounding, Panic,
Life Absorption, Death Breath, Lightning Cowl, Fire Cloak, Winter Skin ranks. No plugin in the list overrides them.

## Fix

Each list verbatim minus the entries whose tome is retired. "Retired" = the winning BOOK (EGO, else FS, else base) or
the winning SPELL it teaches contains EGO's "no longer used" text. Each list keeps 28–90 tomes; the generator asserts
every list loses at least one and keeps at least ten. Entries are removed rather than swapped for EGO's tome of the
same rank: EGO's ranks don't map one to one onto base's, and the lists are flat (every entry level 1, one pick), so
the remaining tomes simply take the share.

Tomes already dropped stay in saves; their spell still works, it just carries EGO's text.
