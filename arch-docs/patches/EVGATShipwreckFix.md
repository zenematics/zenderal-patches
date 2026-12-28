# EVGATShipwreckFix

## Current summary

> The former `CLAUDE.md` allocations row, moved here verbatim on 2026-12-27. Keep it current: it is the
> short version of this doc.

- **Ships:** `Zenderal - EVGAT Shipwreck Fix.esp` (in Patch Collection)
- **Block:** none

EVG Animated Traversal's climb set by the Galleon Wreck (`000998`-`00099B:EVGAT_Enderal.esp`) climbed SureAI's wreck `020F4B`, which Ships of the First Vassals sinks to z -30000: its Up prompt hung in the air (evLRise 2026-12-01). All four disabled xEdit-style; headers from the Jespar Lean Fix (WRLD/persistent cell) and EVGAT (cell `0052A8`). **Load directly after `Zenderal - Jespar Lean Fix.esp`** (ticked there in Ultra + co-op). Generated. Unverified in game

- **Source:** `src/EVGATShipwreckFix/` (generated: `tools/01-build-evgat-shipwreck-fix.py`)
- **Ships:** `Zenderal - EVGAT Shipwreck Fix.esp` (ESL, HEDR 1.7), copy in Patch Collection. **Load directly after
  `Zenderal - Jespar Lean Fix.esp`**; ticked there in Ultra + co-op (2026-12-06).
- **FormID block:** none (four overrides)
- **Status:** built 2026-12-06, round trip identical but for the field order Spriggit writes; unverified in game.

## Why

Player report (evLRise, 2026-12-01, screenshot): "EVG random marker near the Galleon Wreck" - an EVG Animated
Traversal "Up" prompt and its marker hanging in the air beside the wreck on the coast (map marker `0E09EF`).

EVG Animated Traversal - Enderal Addon (`EVGAT_Enderal.esp`) places a climb set at about (-34730, -62580), z 258-366:
markers `000998` / `00099A`, the climb trigger `000999` (all three persistent) and the light `00099B` (temporary, cell
`0052A8`). They climb SureAI's `ShipwreckLarge04` `020F4B` (base `03CCDE`), 635 units away. **Ships of the First
Vassals** sinks that wreck to z -30000 (its way of removing it), so the set climbs nothing.

A binary scan of every enabled Ultra plugin: only EVGAT defines or overrides the four refs; cell `0052A8` is overridden
by FS, EGO, Ships, EVGAT and Occlusion.esp (after us).

## Fix

All four refs copied verbatim from EVGAT and disabled the xEdit way (PerpetuumTheaterEVGATFix's shape: InitiallyDisabled,
enable parent PlayerRef opposite, z -30000). Headers: WRLD + persistent cell from the Jespar Lean Fix's YAML (the plugin
before it), cell `0052A8` from EVGAT's.

## Open

Ships of the First Vassals sinks other SureAI wreck pieces too (`020F4A`, `08498D`, `11A817`-`11A819` nearby); no other
EVGAT ref stands within 2,500 units of the Galleon Wreck, but other coasts are unchecked.
